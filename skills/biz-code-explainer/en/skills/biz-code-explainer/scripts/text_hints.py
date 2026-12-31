#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Em Dash Smoker
"""Find sentences in the code map that may need rewriting.

The model judges the quality of the text readers see under references/writing.md.
This module finds common expressions with regular expressions and only tells where to look again.
The patterns also catch sound sentences and find only some grammar errors, so the results are reported as notes and not errors.
"""
from __future__ import annotations

import re
from typing import Iterable, List, Tuple

HEADLINE_MAX_CHARS = 50      # length of a concluding sentence that reads on one line on a meeting screen
HEADLINE_MIN_CHARS = 13      # a shorter headline often states only a topic without a conclusion
LABEL_MAX_CHARS = 16

# (code, regular expression, advice). Applied to Korean sentences.
# Words that overlap with sound sentences (an absolute path, a gateway and so on) get no word-by-word exceptions, and the model judges them by the advice.
# A list of exception words fails again on words it has not seen, and misses sentences with other words that end in a listed word.
# The dependent noun '셈' is written apart from the word before it, so only '셈' after a space is searched (to tell it from compounds such as 곱셈 and 덧셈).
# Terms that take a run of Korean letters with '[가-힣]+' start matching only at the first letter of a word. Restarting in the middle of a word
# makes time grow with the square of the length on sentences with long runs of Korean letters. The matched positions and displayed words are the same.
COMMON_PATTERNS: List[Tuple[str, str, str]] = [
    ("H-TEXT-MODIFIER", r"(?<![가-힣])[가-힣]+(하는|되는|받은|받는|같은|된|던)\s[가-힣]|(있는|없는|않은|않는|따른|위한|대한|관한|통한|의한|바뀐|도착한|남은)\s[가-힣]|(가능|필요|중요|적합|유효|동일|다양|일정)한\s[가-힣]|(?<![가-힣])(빠른|느린|높은|낮은|큰|작은|많은|적은|새로운|남은)\s[가-힣]",
     "Modifying clause or word. In title, headline and names, turn it into a noun phrase. In other text, split it into condition and handling or replace it with one word"),
    ("H-TEXT-GRAMMAR", r"[가-힣](을|를)\s[가-힣]+(됨|되었음|된다)(\s|$)|되어지|보여지|쓰여지|불리워|되지않|하지않|할수|될수",
     "Check agreement between particles and predicates, double passives and spacing. Restore the omitted particles and predicates, read the sentence and fix it"),
    ("H-TEXT-META", r"(?<![가-힣])(본|이) (도식|문서|자료|쪽)|도식은|분석 결과|분석한 결과|코드를 분석|검토 결과|살펴보|정리하면|요약하면|요청에 따라|요청하신|요청대로|쉽게 말|확인이? 필요|추정됨|추정된|로 보임|(비개발자|참석자|독자)를 위|이번 회의|회의용|회의 범위",
     "Meta-commentary. Remove statements about the diagram, the writing process, the request or the reader, and state what the code does. Put anything unconfirmed in the result report"),
    ("H-TEXT-INTERNAL", r"코드 지도|미귀속|귀속|대상 줄|범위 지문|대조 통과|문장 참고|관계 후보|스킬|(?<![A-Za-z_])(headline|summary|label|facts|anchors|verify_map|render_html|render_pptx|inventory\.py)(?![A-Za-z_])|MECE|SCQA|C4 모델|BPMN",
     "Internal term or method name used for the work. Replace it with the reader's words or delete it (keep it if it is a proper name in the analyzed code)"),
    ("H-TEXT-COUNT", r"(두|세|네|다섯|여섯|일곱|\d+)\s?(가지|개의|곳|경로|계층|단계로|단계이|축|갈래|종의|중 구조)|\d+\s?대\s?(전략|방안|과제|원칙|목표|영역)",
     "Declares a count in advance. State the items in place of the count"),
    ("H-TEXT-REFERENCE", r"\d+\s?쪽|참조|상기|전술|앞서|아래와 같|다음과 같",
     "Points to another place. State the content there (if it is a word for the code reading a value or the name of a field, change it to '조회' or '사용' or keep it)"),
    ("H-TEXT-CONTRAST", r"(가|이) 아닌 |아니라 ", "Contrast construction. State only the subject to convey"),
    ("H-TEXT-SYMBOL", r"—|–|→|↔|=>|\bvs\b|(?<=[가-힣])[·/+](?=[가-힣])",
     "Words joined by a symbol. State the relation with a particle or '및'"),
    ("H-TEXT-EMPHASIS", r"획기적|혁신적|압도적|매우|탁월|핵심적|절대|반드시|유일|완벽",
     "Exaggerated or absolute expression. State the fact and its evidence directly"),
    ("H-TEXT-PLACEHOLDER", r"(것|곳|(?<=\s)셈)(이|을|은|에|으로|임)?(\s|$)",
     "Noun that does not show what it points to. Replace it with the name of the subject"),
    ("H-TEXT-COLLOQUIAL", r"(?<![가-힣])(씀|넣음|뺌|뽑음|줄임|늘림|바꿈|고침|만듦|보냄|받음|찾음)(\s|$)|일단|약간|그냥|나름",
     "Colloquial expression. Replace it with a formal noun of the same meaning (사용, 추가, 제외, 선정, 축소, 확대, 변경, 수정, 생성, 발송, 수신, 조회 and so on)"),
    ("H-TEXT-ENDING", r"[가-힣]다[.\s]*$", "Ends in '-다'. End with a nominal form or a verbal noun of the outline style"),
    ("H-TEXT-POLITE", r"(합니다|입니다|됩니다|습니다|세요)[.\s]*$", "Polite ending. Use the style of the document"),
    ("H-TEXT-JARGON", r"(?<![가-힣])(파이프라인|트리거|매핑|핸들러|파싱|디스패치|인스턴스|콜백|래퍼|로직|페이로드|엔드포인트|맥락|패러다임|함의|층위|게이트)",
     "Implementation term or abstract word readers may not know. Replace it with a business term of the reader"),
]
COMPILED = [(code, re.compile(pattern), advice) for code, pattern, advice in COMMON_PATTERNS]
ADVICE = {code: advice for code, _pattern, advice in COMMON_PATTERNS}
ADVICE.update({
    "H-TEXT-LENGTH": f"Too long. Write headline as a one-line concluding sentence of about {HEADLINE_MAX_CHARS} characters and an element name as a noun phrase of at most {LABEL_MAX_CHARS} characters",
    "H-TEXT-TOPIC": "The headline states only a topic. State the conclusion readers take away with a subject and a predicate",
    "H-TEXT-PERIOD": "Delete the period at the end of the headline",
})


# title, headline and names use no modifying clauses, so every form that modifies with '-한' is searched without a word list.
# In other text, modifying clauses are reduced and not banned, so only the listed words are searched.
NAME_KINDS = frozenset({"title", "headline", "name", "label"})
NAME_MODIFIER = re.compile(r"(?<![가-힣])[가-힣]{2,}한\s[가-힣]")


def _texts(map_data: dict) -> Iterable[Tuple[str, str, str]]:
    """Yield (kind of text, position, text) in order."""
    yield "title", "top-level title", str(map_data.get("title") or "")
    yield "headline", "top-level headline", str(map_data.get("headline") or "")
    for group in map_data.get("groups") or []:
        yield "name", f"group {group.get('id')} label", str(group.get("label") or "")
    for stage in map_data.get("stages") or []:
        yield "name", "top-level stages", str(stage)
    for node in map_data.get("nodes") or []:
        where = f"element {node.get('id')}"
        yield "label", f"{where} label", str(node.get("label") or "")
        yield "summary", f"{where} summary", str(node.get("summary") or "")
        if node.get("headline"):
            yield "headline", f"{where} headline", str(node["headline"])
        for stage in node.get("stages") or []:
            yield "name", f"{where} stages", str(stage)
        for index, fact in enumerate(node.get("facts") or []):
            yield "fact", f"{where} business rule {index + 1}", str(fact.get("text") or "")
    for index, edge in enumerate(map_data.get("edges") or []):
        if edge.get("label"):
            yield "edge", f"relation {index + 1} label", str(edge["label"])
        if edge.get("note"):
            yield "edge", f"relation {index + 1} note", str(edge["note"])
    seen_reasons = set()
    for index, entry in enumerate(map_data.get("exclusions") or []):
        reason = str(entry.get("reason") or "")
        if reason in seen_reasons:
            continue   # The same reason text is used by several items, so it is checked only the first time.
        seen_reasons.add(reason)
        yield "reason", f"exclusion {index + 1} reason", reason


def find_text_hints(map_data: dict) -> List[Tuple[str, str]]:
    """Return a list of (code, position and text). ADVICE holds the fixes. Applied to Korean maps only.

    Words that overlap with terms of the analyzed code ('스킬' in a skill repository and so on) are reported too, and the model decides whether to keep them.
    """
    # A map with language omitted or null is treated as an English map, as in rendering.
    if (map_data.get("language") or "en") != "ko":
        return []
    hints: List[Tuple[str, str]] = []
    for kind, where, text in _texts(map_data):
        if not text:
            continue
        # Whether a modifier was already reported for a sentence is judged only from the results of that sentence. Searching earlier results by position text
        # would mix in results of other sentences with the same position text (several names in stages and so on) and drop the note for this sentence.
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
                hints.append(("H-TEXT-LENGTH", f"{where} ({len(text)} characters) {text}"))
            if len(text) < HEADLINE_MIN_CHARS:
                hints.append(("H-TEXT-TOPIC", f"{where} {text}"))
            if text.rstrip().endswith("."):
                hints.append(("H-TEXT-PERIOD", f"{where} {text}"))
        if kind == "label" and len(text) > LABEL_MAX_CHARS:
            hints.append(("H-TEXT-LENGTH", f"{where} ({len(text)} characters) {text}"))
    return hints
