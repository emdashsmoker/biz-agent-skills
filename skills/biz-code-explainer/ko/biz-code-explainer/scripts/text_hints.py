#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Em Dash Smoker
"""코드 지도의 문장에서 고쳐 쓸 후보를 찾는다.

독자가 읽는 문장의 품질은 모델이 references/writing.md 의 기준으로 판단한다.
이 모듈은 자주 나오는 표현을 정규식으로 찾아 다시 볼 위치만 알려 준다.
정규식은 정상 문장도 찾아내고 문법 오류의 일부만 찾으므로 결과는 오류가 아닌 참고로 보고한다.
"""
from __future__ import annotations

import re
from typing import Iterable, List, Tuple

HEADLINE_MAX_CHARS = 50      # 회의 화면에서 한 줄로 읽히는 결론 문장의 길이
HEADLINE_MIN_CHARS = 13      # 이보다 짧은 headline 은 결론 없이 주제만 적은 경우가 많다
LABEL_MAX_CHARS = 16

# (코드, 정규식, 안내). 한글 문장에 적용한다.
# 정상 문장과 낱말이 겹치는 경우(절대 경로, 게이트웨이 등)는 낱말별 예외를 두지 않고 모델이 안내의 기준으로 판단한다.
# 예외 낱말 목록은 처음 보는 낱말에서 다시 어긋나고 목록의 낱말로 끝나는 다른 낱말의 문장까지 놓치게 한다.
# 의존 명사 '셈'은 앞말과 띄어 쓰므로 공백 뒤의 셈만 찾는다(곱셈, 덧셈 같은 합성어와 구별).
# 한글이 이어진 낱말 앞부분을 '[가-힣]+' 로 받는 항은 낱말의 첫 글자에서만 대조를 시작한다. 낱말 중간에서 다시 시작하면
# 한글이 길게 이어진 문장에서 시간이 길이의 제곱으로 늘어난다. 찾는 위치와 표시하는 낱말은 같다.
COMMON_PATTERNS: List[Tuple[str, str, str]] = [
    ("H-TEXT-MODIFIER", r"(?<![가-힣])[가-힣]+(하는|되는|받은|받는|같은|된|던)\s[가-힣]|(있는|없는|않은|않는|따른|위한|대한|관한|통한|의한|바뀐|도착한|남은)\s[가-힣]|(가능|필요|중요|적합|유효|동일|다양|일정)한\s[가-힣]|(?<![가-힣])(빠른|느린|높은|낮은|큰|작은|많은|적은|새로운|남은)\s[가-힣]",
     "꾸미는 절이나 꾸미는 말. title, headline, 이름에서는 명사구로 전환하고 그 밖의 문장에서는 조건과 처리로 분리하거나 한 낱말로 교체"),
    ("H-TEXT-GRAMMAR", r"[가-힣](을|를)\s[가-힣]+(됨|되었음|된다)(\s|$)|되어지|보여지|쓰여지|불리워|되지않|하지않|할수|될수",
     "조사와 서술어의 호응, 이중 피동, 띄어쓰기 확인. 생략한 조사와 서술어를 되살려 읽고 수정"),
    ("H-TEXT-META", r"(?<![가-힣])(본|이) (도식|문서|자료|쪽)|도식은|분석 결과|분석한 결과|코드를 분석|검토 결과|살펴보|정리하면|요약하면|요청에 따라|요청하신|요청대로|쉽게 말|확인이? 필요|추정됨|추정된|로 보임|(비개발자|참석자|독자)를 위|이번 회의|회의용|회의 범위",
     "메타 서술. 도식, 작성 과정, 요청, 독자에 대한 서술을 지우고 코드가 수행하는 일을 서술. 확정하지 못한 내용은 결과 보고에 기재"),
    ("H-TEXT-INTERNAL", r"코드 지도|미귀속|귀속|대상 줄|범위 지문|대조 통과|문장 참고|관계 후보|스킬|(?<![A-Za-z_])(headline|summary|label|facts|anchors|verify_map|render_html|render_pptx|inventory\.py)(?![A-Za-z_])|MECE|SCQA|C4 모델|BPMN",
     "작업에 사용한 내부 용어나 방법의 이름. 독자의 말로 교체하거나 삭제 (분석 대상 코드의 고유 명칭이면 유지)"),
    ("H-TEXT-COUNT", r"(두|세|네|다섯|여섯|일곱|\d+)\s?(가지|개의|곳|경로|계층|단계로|단계이|축|갈래|종의|중 구조)|\d+\s?대\s?(전략|방안|과제|원칙|목표|영역)",
     "개수를 미리 선언한 표현. 개수 대신 항목의 내용을 서술"),
    ("H-TEXT-REFERENCE", r"\d+\s?쪽|참조|상기|전술|앞서|아래와 같|다음과 같",
     "다른 위치를 가리키는 표현. 가리키는 내용을 그 자리에 서술 (코드가 값을 읽는 동작이나 필드 같은 대상의 이름을 옮긴 말이면 '조회', '사용' 등으로 바꾸거나 유지)"),
    ("H-TEXT-CONTRAST", r"(가|이) 아닌 |아니라 ", "대비 구문. 전달할 대상만 서술"),
    ("H-TEXT-SYMBOL", r"—|–|→|↔|=>|\bvs\b|(?<=[가-힣])[·/+](?=[가-힣])",
     "낱말을 기호로 연결한 표현. 조사나 '및'으로 관계를 서술"),
    ("H-TEXT-EMPHASIS", r"획기적|혁신적|압도적|매우|탁월|핵심적|절대|반드시|유일|완벽",
     "과장이나 단정 표현. 사실과 근거를 직접 서술"),
    ("H-TEXT-PLACEHOLDER", r"(것|곳|(?<=\s)셈)(이|을|은|에|으로|임)?(\s|$)",
     "가리키는 대상이 드러나지 않는 명사. 대상의 이름으로 교체"),
    ("H-TEXT-COLLOQUIAL", r"(?<![가-힣])(씀|넣음|뺌|뽑음|줄임|늘림|바꿈|고침|만듦|보냄|받음|찾음)(\s|$)|일단|약간|그냥|나름",
     "구어 표현. 같은 뜻의 서술성 명사로 교체 (사용, 추가, 제외, 선정, 축소, 확대, 변경, 수정, 생성, 발송, 수신, 조회 등)"),
    ("H-TEXT-ENDING", r"[가-힣]다[.\s]*$", "'-다' 종결. 개조식 명사형이나 서술성 명사로 종결"),
    ("H-TEXT-POLITE", r"(합니다|입니다|됩니다|습니다|세요)[.\s]*$", "존댓말 종결. 문서의 문체로 통일"),
    ("H-TEXT-JARGON", r"(?<![가-힣])(파이프라인|트리거|매핑|핸들러|파싱|디스패치|인스턴스|콜백|래퍼|로직|페이로드|엔드포인트|맥락|패러다임|함의|층위|게이트)",
     "독자가 모를 수 있는 구현 용어나 추상어. 독자의 업무 용어로 교체"),
]
COMPILED = [(code, re.compile(pattern), advice) for code, pattern, advice in COMMON_PATTERNS]
ADVICE = {code: advice for code, _pattern, advice in COMMON_PATTERNS}
ADVICE.update({
    "H-TEXT-LENGTH": f"길이 초과. headline 은 {HEADLINE_MAX_CHARS}자 안팎의 한 줄 결론 문장, 요소 이름은 {LABEL_MAX_CHARS}자 이내의 명사구로 작성",
    "H-TEXT-TOPIC": "주제만 적은 headline. 독자가 얻을 결론을 주어와 서술어로 서술",
    "H-TEXT-PERIOD": "headline 끝의 마침표 삭제",
})


# title, headline, 이름에는 꾸미는 절을 쓰지 않으므로 '-한' 으로 꾸미는 형태를 낱말 목록 없이 모두 찾는다.
# 그 밖의 문장은 꾸미는 절을 줄이는 대상이어서 목록의 낱말만 찾는다.
NAME_KINDS = frozenset({"title", "headline", "name", "label"})
NAME_MODIFIER = re.compile(r"(?<![가-힣])[가-힣]{2,}한\s[가-힣]")


def _texts(map_data: dict) -> Iterable[Tuple[str, str, str]]:
    """(문장 종류, 위치, 문장) 을 차례로 돌려준다."""
    yield "title", "최상위 title", str(map_data.get("title") or "")
    yield "headline", "최상위 headline", str(map_data.get("headline") or "")
    for group in map_data.get("groups") or []:
        yield "name", f"그룹 {group.get('id')} label", str(group.get("label") or "")
    for stage in map_data.get("stages") or []:
        yield "name", "최상위 stages", str(stage)
    for node in map_data.get("nodes") or []:
        where = f"요소 {node.get('id')}"
        yield "label", f"{where} label", str(node.get("label") or "")
        yield "summary", f"{where} summary", str(node.get("summary") or "")
        if node.get("headline"):
            yield "headline", f"{where} headline", str(node["headline"])
        for stage in node.get("stages") or []:
            yield "name", f"{where} stages", str(stage)
        for index, fact in enumerate(node.get("facts") or []):
            yield "fact", f"{where} 업무 규칙 {index + 1}", str(fact.get("text") or "")
    for index, edge in enumerate(map_data.get("edges") or []):
        if edge.get("label"):
            yield "edge", f"관계 {index + 1} label", str(edge["label"])
        if edge.get("note"):
            yield "edge", f"관계 {index + 1} note", str(edge["note"])
    seen_reasons = set()
    for index, entry in enumerate(map_data.get("exclusions") or []):
        reason = str(entry.get("reason") or "")
        if reason in seen_reasons:
            continue   # 같은 사유 문구는 여러 항목에 쓰이므로 처음 한 번만 점검한다.
        seen_reasons.add(reason)
        yield "reason", f"제외 {index + 1} reason", reason


def find_text_hints(map_data: dict) -> List[Tuple[str, str]]:
    """(코드, 위치와 문장) 목록을 돌려준다. 고치는 방법은 ADVICE 에 있다. 한국어 지도에만 적용한다.

    분석 대상의 용어와 겹치는 낱말(스킬 저장소의 '스킬' 등)도 알리며 유지 여부는 모델이 판단한다.
    """
    # language 를 생략하거나 null 로 적은 지도는 조판과 같이 한국어 지도로 본다.
    if (map_data.get("language") or "ko") != "ko":
        return []
    hints: List[Tuple[str, str]] = []
    for kind, where, text in _texts(map_data):
        if not text:
            continue
        # 같은 문장에서 꾸미는 말을 이미 알렸는지는 이 문장의 결과로만 판단한다. 위치 표기로 앞의 결과를 찾으면
        # 위치 표기가 같은 다른 문장(stages 의 여러 이름 등)의 결과와 섞여 이 문장의 참고가 빠진다.
        modifier_found = False
        for code, pattern, _advice in COMPILED:
            found = pattern.search(text)
            if found:
                hints.append((code, f"{where} [{found.group(0).strip()}] {text}"))
                modifier_found = modifier_found or code == "H-TEXT-MODIFIER"
        if kind in NAME_KINDS and not modifier_found:
            found = NAME_MODIFIER.search(text)
            if found:
                hints.append(("H-TEXT-MODIFIER", f"{where} [{found.group(0).strip()}] {text}"))
        if kind == "headline":
            if len(text) > HEADLINE_MAX_CHARS:
                hints.append(("H-TEXT-LENGTH", f"{where} ({len(text)}자) {text}"))
            if len(text) < HEADLINE_MIN_CHARS:
                hints.append(("H-TEXT-TOPIC", f"{where} {text}"))
            if text.rstrip().endswith("."):
                hints.append(("H-TEXT-PERIOD", f"{where} {text}"))
        if kind == "label" and len(text) > LABEL_MAX_CHARS:
            hints.append(("H-TEXT-LENGTH", f"{where} ({len(text)}자) {text}"))
    return hints
