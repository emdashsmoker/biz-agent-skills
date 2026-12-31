#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Em Dash Smoker
"""코드 지도를 쪽 단위의 도형 목록으로 바꾼다.

HTML 조판과 PPTX 조판이 이 모듈의 결과를 함께 사용한다. 좌표를 한곳에서
계산해야 두 산출 형식의 도식이 같은 배치가 된다.
좌표 단위는 가로 1280, 세로 720 인 쪽의 1/96 인치이다.
"""
from __future__ import annotations

import math
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from codemap_core import CodeMapError, DEFAULT_INCLUDE, LANGUAGE_BY_SUFFIX, load_map, untagged_name
from verify_map import MapKind, NodeKind, Report, children_of, verify

# ---------------------------------------------------------------- 쪽 규격
PAGE_W, PAGE_H = 1280, 720
MARGIN_X, MARGIN_TOP, MARGIN_BOTTOM = 48, 30, 30
EYEBROW_SIZE, HEADLINE_SIZE, FOOTER_SIZE, GROUP_SIZE = 16, 26, 16, 18
HEADLINE_MAX_LINES = 2
HEADLINE_LINE_HEIGHT = 1.25
PAGE_NO_W = 90
BREAKDOWN_LISTED = 12  # 배치 오류에서 줄 수 내역을 알려 줄 요소의 수
BOX_OVERHEAD = 36      # 상자 하나의 위아래 여백과 문단 사이 간격의 근사값
HEADLINE_GAP_ABOVE, HEADLINE_GAP_BELOW = 4, 12
FOOTER_GAP_ABOVE = 10    # 도식의 아래쪽 끝과 하단 표기 사이 간격
STAGE_GAP_BELOW = 8      # 단계 이름 줄과 첫 행 사이 간격
LABEL_COL_MIN_W, LABEL_COL_MAX_W, LABEL_COL_GAP = 80, 150, 18
RANK_GAP = 44            # 업무 프로세스 도식에서 관계선이 지나가는 단계 사이 간격
LAYER_GAP = 36           # 아키텍처 도식에서 관계선이 지나가는 계층 사이 간격
LANE_GAP = 20            # 업무 프로세스 도식의 담당 주체 사이 간격
STACK_GAP = 10           # 같은 칸에 쌓인 상자 사이 간격
ARCH_BOX_GAP = 24        # 아키텍처 도식의 같은 계층 상자 사이 간격
MIN_BOX_W, MAX_PROCESS_BOX_W = 150, 420
MIN_CHARS_PER_LINE = 11   # 글자를 키울 때에도 설명 한 줄에 담겨야 하는 전각 글자 수
BOX_PAD_X, BOX_PAD_Y = 14, 8
LEGEND_H, LEGEND_SWATCH, LEGEND_ITEM_GAP = 28, 16, 24
LEGEND_SWATCH_GAP = 8    # 범례의 색 견본과 이름 사이 간격
GUTTER_PAD = 9
LINE_HEIGHT = 1.3
SCALES = (1.3, 1.25, 1.2, 1.15, 1.1, 1.05, 1.0)   # 큰 값부터 시도하여 쪽에 담기는 첫 값을 사용
# 도식 쪽의 headline 과 코드 대응표 쪽의 표 제목이 놓이는 높이. 두 조판이 같은 값을 쓴다.
HEADLINE_Y = MARGIN_TOP + EYEBROW_SIZE * LINE_HEIGHT + HEADLINE_GAP_ABOVE

# ---------------------------------------------------------------- 글자 폭 추정
# 글꼴 파일 없이 줄바꿈을 계산하기 위한 근사값(em). 한글과 한자는 전각 폭이다.
EM_WIDE, EM_SPACE, EM_UPPER, EM_LOWER, EM_DIGIT, EM_NARROW, EM_OTHER = 0.96, 0.30, 0.68, 0.55, 0.58, 0.32, 0.60
NARROW_CHARS = set("ilI.,:;'|!()[]{}jtf")
SCRIPT_SWITCH_EM = 0.2   # 일부 조판기는 한글과 영문이 바뀌는 자리에 간격을 넣는다
BOLD_FACTOR = 1.05
WIDTH_SAFETY = 0.96      # 실제 글꼴이 근사값보다 넓은 경우에 대비한 여유
SOFT_BREAK_AFTER = "_./:-"

# theme 의 값은 HTML, SVG, PPTX 에 그대로 기록된다. 색상은 두 산출 형식이 함께 읽는 '#RRGGBB' 만,
# 글꼴은 글꼴 이름에 쓰이는 글자만 받아 다른 내용이 산출물에 섞여 들어가지 않게 한다.
THEME_COLOR = re.compile(r"#[0-9A-Fa-f]{6}")
THEME_FONT = re.compile(r"[\w\s'\",.\-]+")
THEME_FONT_KEYS = ("font_family", "font_stack")
DEFAULT_THEME = {
    "font_family": "NanumGothic",
    "font_stack": "'NanumGothic','Nanum Gothic','Noto Sans KR','Noto Sans CJK KR','Malgun Gothic','Apple SD Gothic Neo',sans-serif",
    "ink": "#1A1A1A", "muted": "#4D4D4D", "deep": "#2E4873", "base": "#6B8EC2",
    "mid": "#B4C6E0", "light": "#DCE5F2", "faint": "#F2F5FA", "paper": "#FFFFFF",
}


@dataclass(frozen=True)
class RoleStyle:
    size: float
    bold: bool
    color: str
    gap_before: float


ROLE_STYLE = {
    "label": RoleStyle(18, True, "ink", 0),
    "summary": RoleStyle(16, False, "ink", 3),
    "fact": RoleStyle(16, False, "ink", 3),
    "outcome": RoleStyle(16, False, "deep", 3),
    "tag": RoleStyle(16, False, "muted", 5),
    "child": RoleStyle(16, False, "muted", 5),
}
BODY_LINE_PX = ROLE_STYLE["summary"].size * LINE_HEIGHT   # 분량 안내에서 높이를 줄 수로 환산하는 기준


# 상자마다 여러 개가 올 수 있는 문단(업무 규칙, 관계)은 목록으로 표시한다. 둘째 줄부터 기호 너비만큼 들여 써서
# 항목의 경계가 줄 시작 위치로 드러나게 한다. 설명과 코드 위치는 상자마다 하나이므로 기호를 붙이지 않는다.
BULLET = "•"
BULLET_ROLES = ("fact", "outcome")
BULLET_INDENT_EM = 0.7


def bullet_indent(size: float) -> float:
    return BULLET_INDENT_EM * size


# 배치 오류에서 줄 수 내역을 알려 줄 때 쓰는 문단 종류의 이름
ROLE_PART = {"label": "이름", "summary": "설명", "fact": "규칙", "outcome": "관계", "tag": "위치", "child": "하위 요소"}


@dataclass(frozen=True)
class KindStyle:
    fill: str
    stroke: str
    dashed: bool


_PLAIN = KindStyle("paper", "base", False)
KIND_STYLE = {
    NodeKind.STEP.value: _PLAIN,
    NodeKind.COMPONENT.value: _PLAIN,
    NodeKind.INTERFACE.value: _PLAIN,
    NodeKind.DECISION.value: KindStyle("light", "base", False),
    NodeKind.STORE.value: KindStyle("mid", "base", False),
    NodeKind.SUPPORT.value: KindStyle("faint", "mid", False),
    NodeKind.EXTERNAL.value: KindStyle("paper", "base", True),
}

TEXT = {
    "ko": {
        "kind.step": "단계", "kind.decision": "판단", "kind.component": "구성 요소",
        "kind.store": "데이터 저장소", "kind.interface": "접점", "kind.support": "공통 기능",
        "kind.external": "외부 주체",
        "detail.process": "(세부 단계) {names} ({page}쪽)", "detail.architecture": "(세부 구성) {names} ({page}쪽)",
        "detail_compact.process": "(세부 단계) {page}쪽", "detail_compact.architecture": "(세부 구성) {page}쪽",
        "and_more": "{names} 등", "next.process": "다음 단계", "next.architecture": "사용 대상",
        "next.external": "연계 대상", "next.other": "연결 대상", "instruction_prefix": "(지침)", "guide_prefix": "(안내)", "guide_note": "(안내) 사람이 읽는 문서의 내용", "instruction_note": "(지침) AI 모델에 요청하는 규칙",
        "more": "외\u00a0{n}건",
        "stamp_scope": "(분석 범위) 파일 {files}개 {lines}줄 가운데 도식 반영 {anchored}줄, 제외 {excluded}줄",
        "stamp_draft": "(초안) 코드와 일치하지 않는 항목 {n}건",
        "result_pass": "모든 요소, 관계, 규칙의 코드 위치가 원본 코드에 있고 범위의 모든 줄이 반영이나 제외로 분류됨",
        "trace": "코드 대응표", "t_summary": "코드 대조 결과", "t_nodes": "요소별 코드 위치",
        "t_edges": "관계별 근거 코드", "t_facts": "규칙별 근거 코드", "t_exclusions": "도식 제외 대상", "scope_exclude": "제외",
        "c_id": "요소 번호", "c_node": "도식 요소", "c_kind": "요소 종류", "c_code": "코드 위치", "c_lines": "줄 수",
        "c_from": "출발 요소", "c_to": "도착 요소", "c_note": "관계 설명", "c_evidence": "근거 코드", "table_only": "(도식 생략)",
        "c_fact": "규칙", "c_reason": "제외 사유", "c_item": "항목", "c_value": "내용",
        "children": "하위 요소: {names}", "external_note": "분석 범위 밖의 주체",
        "s_result": "대조 결과", "s_scope": "분석 범위", "s_files": "코드 파일 수",
        "s_target": "코드 줄 수(공백 줄 제외)", "s_anchored": "도식에 반영한 줄 수", "s_excluded": "제외한 줄 수",
        "s_unassigned": "반영과 제외가 정해지지 않은 줄 수", "s_digest": "대조 범위 확인 번호",
        "lines_unit": "{n}줄", "whole": "전체", "partial": "이 가운데 {n}줄", "continued": "(계속)",
        "glob_files": "{pattern} (파일 {n}개)",
    },
    "en": {
        "kind.step": "Step", "kind.decision": "Decision", "kind.component": "Component",
        "kind.store": "Data store", "kind.interface": "Interface", "kind.support": "Shared function",
        "kind.external": "External party",
        "detail.process": "(Steps inside) {names} (p.{page})", "detail.architecture": "(Parts inside) {names} (p.{page})",
        "detail_compact.process": "(Steps inside) p.{page}", "detail_compact.architecture": "(Parts inside) p.{page}",
        "and_more": "{names} and others", "next.process": "Next", "next.architecture": "Uses",
        "next.external": "Connects to", "next.other": "Related", "instruction_prefix": "(instruction)", "guide_prefix": "(guide)",
        "guide_note": "(guide) Content of a document for human readers",
        "instruction_note": "(instruction) Rule requested of the AI model",
        "more": "+{n}\u00a0more",
        "stamp_scope": "(Scope) {lines} lines in {files} files: {anchored} shown in the diagram, {excluded} excluded",
        "stamp_draft": "(Draft) {n} items do not match the code",
        "result_pass": "Every code location of the elements, relations and rules exists in the source, and every line in scope is reflected or excluded",
        "trace": "Code reference tables", "t_summary": "Check against the code", "t_nodes": "Code locations by element",
        "t_edges": "Evidence for relations", "t_facts": "Evidence for rules", "t_exclusions": "Excluded code", "scope_exclude": "exclude",
        "c_id": "No.", "c_node": "Element", "c_kind": "Kind", "c_code": "Code location", "c_lines": "Lines",
        "c_from": "From", "c_to": "To", "c_note": "Relation", "c_evidence": "Evidence", "table_only": "(not drawn)",
        "c_fact": "Rule", "c_reason": "Reason", "c_item": "Item", "c_value": "Value",
        "children": "Children: {names}", "external_note": "Outside the scope",
        "s_result": "Result", "s_scope": "Scope", "s_files": "Code files",
        "s_target": "Code lines (blank lines excluded)", "s_anchored": "Lines shown in the diagram", "s_excluded": "Excluded lines",
        "s_unassigned": "Lines neither shown nor excluded", "s_digest": "Scope check number",
        "lines_unit": "{n}", "whole": "all", "partial": "{n} lines of these", "continued": "(continued)",
        "glob_files": "{pattern} ({n} files)",
    },
}
MAX_CHILD_NAMES = 3      # 상위 요소 상자에 적는 하위 요소 이름의 수


class LayoutError(CodeMapError):
    """도식이 쪽에 담기지 않을 때 발생한다. 코드 지도를 고쳐 해결한다."""


# ---------------------------------------------------------------- 도형
@dataclass
class TextBlock:
    role: str
    lines: List[str]     # 추정 글자 폭으로 미리 나눈 줄 (SVG 조판용)
    text: str = ""       # 나누기 전의 문장 (조판기가 직접 줄을 바꾸는 PPTX 조판용)
    prefix: str = ""     # 첫 줄 앞부분에 놓이는 요소 식별자
    bullet: bool = False  # 목록 항목이면 앞에 기호를 두고 모든 줄을 기호 너비만큼 들여 쓴다


@dataclass
class Box:
    node_id: str
    kind: str
    x: float
    y: float
    w: float
    h: float
    scale: float
    blocks: List[TextBlock]
    rank: int = 0
    order: int = 0

    @property
    def cx(self) -> float:
        return self.x + self.w / 2

    @property
    def cy(self) -> float:
        return self.y + self.h / 2


@dataclass
class Label:
    role: str            # eyebrow, headline, group, stage, footer, page_no, legend
    x: float
    y: float             # 첫 줄의 위쪽 경계
    w: float
    size: float
    lines: List[str]
    bold: bool = False
    color: str = "ink"
    align: str = "left"


@dataclass
class Connector:
    points: List[Tuple[float, float]]


@dataclass
class Rule:
    x1: float
    y1: float
    x2: float
    y2: float


@dataclass
class Swatch:
    x: float
    y: float
    size: float
    kind: str


@dataclass
class Page:
    number: int
    parent_id: Optional[str]
    boxes: List[Box] = field(default_factory=list)
    labels: List[Label] = field(default_factory=list)
    connectors: List[Connector] = field(default_factory=list)
    rules: List[Rule] = field(default_factory=list)
    swatches: List[Swatch] = field(default_factory=list)


@dataclass
class Table:
    key: str
    title: str
    columns: List[str]
    fractions: List[float]          # 열 너비 비율
    rows: List[List[str]]
    row_ids: List[Optional[str]] = field(default_factory=list)


@dataclass
class Document:
    title: str
    language: str
    theme: Dict[str, str]
    pages: List[Page]
    tables: List[Table]
    node_page: Dict[str, int]       # 요소가 그려진 쪽 번호
    verified: bool


# ---------------------------------------------------------------- 글자 계산
NO_BREAK_SPACE = "\u00a0"
BREAKABLE_SPACE = re.compile(r"[ \t\n\r\f\v]+")


def _char_em(ch: str) -> float:
    if ch in (" ", NO_BREAK_SPACE):
        return EM_SPACE
    if unicodedata.east_asian_width(ch) in ("W", "F"):
        return EM_WIDE
    if ch in NARROW_CHARS:
        return EM_NARROW
    if ch.isupper():
        return EM_UPPER
    if ch.isdigit():
        return EM_DIGIT
    if ch.islower():
        return EM_LOWER
    return EM_OTHER


def text_width(text: str, size: float, bold: bool = False) -> float:
    total, previous_wide = 0.0, None
    for ch in text:
        total += _char_em(ch)
        if ch == " ":
            continue
        wide = unicodedata.east_asian_width(ch) in ("W", "F")
        if previous_wide is not None and wide != previous_wide:
            total += SCRIPT_SWITCH_EM
        previous_wide = wide
    return total * size * (BOLD_FACTOR if bold else 1.0)


SHORT_TAIL_CHARS = 3


def notice(message: str) -> None:
    """조판은 계속하되 작성자가 알아야 할 조정을 표준 오류에 알린다."""
    print(f"참고: {message}", file=sys.stderr)

COMPACT_SYMBOL_CHARS = 32
SYMBOL_KEYWORDS = frozenset("def fn func function class struct interface enum const let var async await export default "
                            "public private protected static final void return new if for while "
                            "pub crate unsafe extern impl trait mod fun suspend override virtual inline abstract internal mut dyn".split())
FILE_LIKE_SUFFIXES = frozenset(LANGUAGE_BY_SUFFIX) | {".md", ".txt", ".json", ".yaml", ".yml", ".toml", ".xml", ".html", ".css", ".csv"}


def _split_long_word(word: str, limit: float, size: float, bold: bool) -> List[str]:
    """한 줄보다 긴 낱말을 나눈다. 식별자의 구분 문자 뒤에서 먼저 나눈다."""
    pieces, current = [], ""
    for ch in word:
        if current and text_width(current + ch, size, bold) > limit:
            cut = max((current.rfind(c) for c in SOFT_BREAK_AFTER), default=-1)
            # 구분 문자가 없는 식별자는 소문자 뒤의 대문자 앞(camelCase 경계)에서 나눈다.
            camel = max((m.start() for m in re.finditer(r"[a-z0-9](?=[A-Z])", current)), default=-1)
            cut = max(cut, camel)
            if 0 < cut < len(current) - 1:
                pieces.append(current[:cut + 1])
                current = current[cut + 1:]
            else:
                pieces.append(current)
                current = ""
        current += ch
    if current:
        pieces.append(current)
    # 'folder/' 와 '**' 처럼 끝 조각이 몇 글자뿐이면 앞 조각의 마지막 구분 문자에서 다시 나눈다.
    if len(pieces) >= 2 and len(pieces[-1]) <= SHORT_TAIL_CHARS:
        previous = pieces[-2]
        # 경로는 폴더 경계에서 나누고 폴더 경계가 없으면 다른 구분 문자에서 나눈다.
        cut = previous[:-1].rfind("/")
        if cut <= 0:
            cut = max((previous[:-1].rfind(c) for c in SOFT_BREAK_AFTER), default=-1)
        moved = previous[cut + 1:] + pieces[-1]
        if cut > 0 and text_width(moved, size, bold) <= limit:
            pieces[-2:] = [previous[:cut + 1], moved]
    return pieces


def wrap_text(text: str, width: float, size: float, bold: bool = False) -> List[str]:
    """낱말 단위로 줄을 바꾼다. 낱말 중간의 줄바꿈은 낱말이 한 줄보다 길 때만 한다."""
    limit = width * WIDTH_SAFETY
    lines: List[str] = []
    current = ""
    # 줄바꿈 금지 공백('외 2건' 등)으로 이은 낱말은 한 낱말로 다룬다. str.split() 은 그 공백에서도 나누므로 따로 나눈다.
    for word in BREAKABLE_SPACE.split(text.strip()):
        candidate = f"{current} {word}" if current else word
        if text_width(candidate, size, bold) <= limit:
            current = candidate
            continue
        if current:
            lines.append(current)
        if text_width(word, size, bold) <= limit:
            current = word
        else:
            pieces = _split_long_word(word, limit, size, bold)
            lines.extend(pieces[:-1])
            current = pieces[-1]
    if current:
        lines.append(current)
    return lines or [""]


def truncate_text(text: str, width: float, size: float) -> str:
    if text_width(text, size) <= width * WIDTH_SAFETY:
        return text
    while text and text_width(text + "…", size) > width * WIDTH_SAFETY:
        text = text[:-1]
    return text + "…"


# ---------------------------------------------------------------- 쪽 구성 준비
@dataclass
class PageEdge:
    source: str
    target: str
    label: str = ""


@dataclass
class Draft:
    """좌표를 정하기 전의 상자. 배치에 필요한 내용과 칸 위치를 가진다."""
    node: dict
    paragraphs: List[Tuple[str, str, str]]   # (role, text, prefix)
    group_index: int
    rank: int = 0
    order: int = 0


def _ancestors(node_id: str, by_id: Dict[str, dict]) -> List[str]:
    chain = [node_id]
    while by_id[chain[-1]].get("parent") is not None:
        chain.append(by_id[chain[-1]]["parent"])
    return chain


def _on_page(node_id: str, by_id: Dict[str, dict], on_page: set) -> Optional[str]:
    """관계의 끝점을 이 쪽에서 대표하는 요소를 구한다.

    외부 주체는 상위 요소의 구성 요소가 아니므로 상위 요소로 바꾸어 표시하지 않는다.
    """
    if by_id[node_id].get("kind") == NodeKind.EXTERNAL.value:
        return node_id if node_id in on_page else None
    return next((a for a in _ancestors(node_id, by_id) if a in on_page), None)


def page_edges(map_data: dict, page_ids: List[str], by_id: Dict[str, dict]
               ) -> Tuple[List[PageEdge], Dict[str, List[Tuple[str, str]]]]:
    """쪽에 그릴 관계와 쪽 밖으로 나가는 관계를 구한다.

    하위 요소 사이의 관계는 상위 도식에서 상위 요소 사이의 관계로 표시한다.
    """
    on_page = set(page_ids)
    edges: Dict[Tuple[str, str], PageEdge] = {}
    labels: Dict[Tuple[str, str], List[str]] = {}
    leaving: Dict[str, List[Tuple[str, str]]] = {}   # 요소별 (관계 label, 쪽 밖 대상 id)
    for edge in map_data.get("edges") or []:
        if edge.get("table_only"):
            continue   # 도식에 담기지 않는 관계는 코드 대응표에만 수록한다.
        source = _on_page(edge["from"], by_id, on_page)
        target = _on_page(edge["to"], by_id, on_page)
        if source is None:
            continue
        to_external = by_id[edge["to"]].get("kind") == NodeKind.EXTERNAL.value
        if target is None and to_external and source != edge["from"]:
            # 상세 쪽에만 있는 외부 주체와의 관계는 출발 요소가 직접 놓인 쪽과 그 주체의 쪽에서만 표시한다.
            # 상위 요소로 묶인 쪽에서는 그 주체가 속한 상위 요소와의 관계처럼 보이지 않게 생략한다.
            continue
        if target is None:
            item = (str(edge.get("label") or ""), edge["to"])
            if item not in leaving.setdefault(source, []):
                leaving[source].append(item)
            continue
        if source == target:
            continue
        labels.setdefault((source, target), []).append(str(edge.get("label") or ""))
        edges.setdefault((source, target), PageEdge(source, target))
    for key, edge in edges.items():
        # 하위 관계 여럿이 상위 관계 하나로 합쳐질 때 label 이 하나로 같으면 그 label 을 유지한다.
        distinct = set(labels[key])
        edge.label = distinct.pop() if len(distinct) == 1 else ""
    return list(edges.values()), leaving


def _symbol_label(symbol: str) -> str:
    """상자의 코드 위치에 적을 식별자 표기를 정한다. 긴 코드 조각은 그 조각을 대표하는 이름 하나로 줄인다."""
    # 'review.md' 같은 파일 이름은 통째로 표시한다.
    file_like = Path(symbol).suffix.lower() in FILE_LIKE_SUFFIXES
    dotted = re.fullmatch(r"[\w.$]+", symbol) and not file_like
    # 'Class.method' 처럼 대문자로 시작하는 형식 이름 뒤의 마디와 어셈블리 지역 레이블('.loop')의 점만 줄인다.
    # 파일 이름('xv6.img' 등), 모듈과 변수를 앞에 둔 호출('json.loads' 등), 마디가 많은 설정 키는
    # 앞 마디가 대상을 알려 주므로 그대로 둔다.
    if dotted and symbol.count(".") == 1 and (symbol[:1].isupper() or symbol.startswith(".")):
        return symbol.split(".")[-1]
    # 낱말과 공백만 있는 식별자('fn run', 문서의 절 제목 등)와 공백 없는 짧은 조각('/api/extra/abort' 등)은 그대로 표시한다.
    plain = re.fullmatch(r"[\w \-]+", symbol)
    compact = " " not in symbol.strip() and len(symbol) <= COMPACT_SYMBOL_CHARS
    if dotted or plain or compact:
        return symbol
    # 그 밖의 코드 조각('Task(priority: .background)' 등)은 괄호 앞에 놓인 이름을 먼저 찾고 없으면 예약어가 아닌 첫 낱말을 쓴다.
    fragment = re.sub(r"^\s*func\s*\([^)]*\)\s*", "func ", symbol)   # Go 의 수신자 표기는 이름이 아니다.
    called = [word for word in re.findall(r"([A-Za-z_]\w*)\s*\(", fragment) if word.lower() not in SYMBOL_KEYWORDS]
    words_in = [word for word in re.findall(r"[A-Za-z_]\w*", fragment) if word.lower() not in SYMBOL_KEYWORDS]
    leading = re.search(r"[A-Za-z_]\w*", symbol)
    return (called or words_in or [leading.group(0) if leading else symbol])[0]


def _tag_text(node: dict, report: Report, words: Dict[str, str]) -> str:
    anchors = report.node_anchors.get(node["id"]) or []
    if not anchors:
        return ""
    first = anchors[0]
    # glob 위치 하나는 파일 여럿으로 해석되므로 지도에 적은 위치의 수로 나머지를 센다.
    others = len({a.source or (a.file, a.start, a.end) for a in anchors}) - 1
    if first.source:
        return first.source + (" " + words["more"].format(n=others) if others else "")
    # 파일 이름 뒤에 '#' 로 붙인 꼬리표는 상자에서 생략하고 코드 대응표에 전체 경로로 표기한다.
    name = untagged_name(first.file)
    if first.symbol:
        text = f"{name} {_symbol_label(first.symbol)}"
    elif first.whole_file:
        text = name
    else:
        text = f"{name} {first.start}-{first.end}"
    if others:
        text += " " + words["more"].format(n=others)
    return text


def _forward_across_pages(source_id: str, target_id: str, by_id: Dict[str, dict]) -> bool:
    """다른 쪽에 있는 대상이 뒤 단계인지 판정한다. 두 요소의 상위 요소가 갈라지는 계층의 단계 순서를 비교한다."""
    def lineage(node_id: Optional[str]) -> List[dict]:
        chain: List[dict] = []
        while node_id and node_id in by_id and len(chain) <= len(by_id):
            chain.append(by_id[node_id])
            node_id = by_id[node_id].get("parent")
        return chain[::-1]
    for ours, theirs in zip(lineage(source_id), lineage(target_id)):
        if ours["id"] != theirs["id"]:
            return (theirs.get("col") or 0) > (ours.get("col") or 0)
    return True


def _default_relation_label(target: dict, map_kind: str, words: Dict[str, str], forward: bool = True) -> str:
    """label 이 없는 관계를 상자 안에 적을 때의 표기. 공통 기능과 저장소는 다음 단계가 아닌 사용 대상이다."""
    if target["kind"] == NodeKind.EXTERNAL.value:
        return words["next.external"]   # 범위 밖의 사람과 시스템은 단계도 구성 요소도 아니다.
    uses = map_kind == MapKind.ARCHITECTURE.value or target["kind"] in (NodeKind.SUPPORT.value, NodeKind.STORE.value)
    if uses:
        return words["next.architecture"]
    # 같은 단계나 앞 단계로 가는 관계는 순서가 아니므로 다음 단계로 적지 않는다.
    return words["next.process"] if forward else words["next.other"]


def _drawable(a: Draft, b: Draft) -> bool:
    """이웃한 단계나 계층, 같은 단계의 바로 옆 상자 사이에만 선을 긋는다."""
    if abs(a.rank - b.rank) == 1:
        return True
    return a.rank == b.rank and abs(a.order - b.order) == 1


# ---------------------------------------------------------------- 배치
@dataclass
class Area:
    x: float
    y: float
    w: float
    h: float


def _box_blocks(draft: Draft, inner_w: float, scale: float) -> Tuple[List[TextBlock], float]:
    blocks, height = [], 2 * BOX_PAD_Y * scale
    for role, text, prefix in draft.paragraphs:
        style = ROLE_STYLE[role]
        size = style.size * scale
        full = f"{prefix} {text}" if prefix else text
        bullet = role in BULLET_ROLES
        lines = wrap_text(full, inner_w - (bullet_indent(size) if bullet else 0.0), size, style.bold)
        blocks.append(TextBlock(role, lines, full, prefix, bullet))
        height += style.gap_before * scale + len(lines) * size * LINE_HEIGHT
    return blocks, height


def _label_col_width(drafts: List[Draft], groups: List[dict], scale: float) -> float:
    """그룹 이름 열의 너비. 이름이 짧으면 열을 좁혀 상자에 너비를 돌려준다."""
    widest = max(text_width(groups[d.group_index]["label"], GROUP_SIZE * scale, True) for d in drafts)
    return min(LABEL_COL_MAX_W, max(LABEL_COL_MIN_W, widest / WIDTH_SAFETY + 2))


Placed = Tuple[List[Box], List[Label], List[Rule], float]   # 마지막 값은 도식의 아래쪽 끝


def _group_label(group: dict, x: float, y: float, label_w: float, scale: float) -> Tuple[Label, float]:
    """행의 왼쪽에 놓는 그룹 이름과 그 이름이 행의 위쪽 끝에서 차지하는 높이를 돌려준다.

    이름이 여러 줄이어서 상자보다 길게 내려오면 다음 행의 이름과 겹치므로 행의 높이를 정할 때 이 높이도 반영한다.
    """
    size = GROUP_SIZE * scale
    lines = wrap_text(group["label"], label_w, size, True)
    label = Label("group", x, y + BOX_PAD_Y * scale, label_w, size, lines, bold=True, color="deep")
    return label, BOX_PAD_Y * scale + len(lines) * size * LINE_HEIGHT


def _too_large(scale: float, box_w: float) -> bool:
    """상자 너비에 비해 글자가 커서 줄바꿈이 잦아지는 배율인지 판단한다."""
    if scale == min(SCALES):
        return False
    return box_w - 2 * BOX_PAD_X * scale < MIN_CHARS_PER_LINE * ROLE_STYLE["summary"].size * scale


def _layout_process(drafts: List[Draft], groups: List[dict], stages: List[str],
                    area: Area, scale: float) -> Placed:
    rank_count = max(d.rank for d in drafts) + 1
    label_w = _label_col_width(drafts, groups, scale)
    grid_x = area.x + label_w + LABEL_COL_GAP
    box_w = min(MAX_PROCESS_BOX_W, (area.x + area.w - grid_x - (rank_count - 1) * RANK_GAP) / rank_count)
    if box_w < MIN_BOX_W:
        raise LayoutError(f"단계가 {rank_count}개여서 상자 너비가 {box_w:.0f} 로 최소 {MIN_BOX_W} 보다 좁음 "
                          "(단계 수를 줄이거나 요소를 상위 요소로 묶어 상세 도식으로 분리)")
    if _too_large(scale, box_w):
        return [], [], [], float("inf")
    inner_w = box_w - 2 * BOX_PAD_X * scale
    labels: List[Label] = []
    y = area.y
    if any(stages):
        size = GROUP_SIZE * scale
        for rank in range(rank_count):
            text = stages[rank] if rank < len(stages) else ""
            labels.append(Label("stage", grid_x + rank * (box_w + RANK_GAP), y, box_w, size,
                                wrap_text(text, box_w, size, True)[:1], bold=True))
        y += size * LINE_HEIGHT + STAGE_GAP_BELOW * scale
    measured = {id(d): _box_blocks(d, inner_w, scale) for d in drafts}
    boxes: List[Box] = []
    rules: List[Rule] = []
    used_groups = [g for g in range(len(groups)) if any(d.group_index == g for d in drafts)]
    for position, group_index in enumerate(used_groups):
        lane = [d for d in drafts if d.group_index == group_index]
        cells: Dict[int, List[Draft]] = {}
        for draft in lane:
            cells.setdefault(draft.rank, []).append(draft)
        single_height = max(measured[id(d)][1] for d in lane)
        lane_height = 0.0
        for rank, stacked in cells.items():
            cursor = y
            for draft in stacked:
                blocks, natural = measured[id(draft)]
                height = single_height if len(stacked) == 1 else natural
                boxes.append(Box(draft.node["id"], draft.node["kind"],
                                 grid_x + rank * (box_w + RANK_GAP), cursor, box_w, height,
                                 scale, blocks, draft.rank, draft.order))
                cursor += height + STACK_GAP * scale
            lane_height = max(lane_height, cursor - STACK_GAP * scale - y)
        label, label_height = _group_label(groups[group_index], area.x, y, label_w, scale)
        labels.append(label)
        y += max(lane_height, label_height)
        if position < len(used_groups) - 1:
            rules.append(Rule(area.x, y + LANE_GAP / 2, area.x + area.w, y + LANE_GAP / 2))
            y += LANE_GAP
    return boxes, labels, rules, y


def _layout_architecture(drafts: List[Draft], groups: List[dict], area: Area, scale: float) -> Placed:
    label_w = _label_col_width(drafts, groups, scale)
    grid_x = area.x + label_w + LABEL_COL_GAP
    grid_w = area.x + area.w - grid_x
    boxes: List[Box] = []
    labels: List[Label] = []
    y = area.y
    rank_count = max(d.rank for d in drafts) + 1
    for rank in range(rank_count):
        row = sorted((d for d in drafts if d.rank == rank), key=lambda d: d.order)
        box_w = (grid_w - (len(row) - 1) * ARCH_BOX_GAP) / len(row)
        if box_w < MIN_BOX_W:
            raise LayoutError(f"계층 '{groups[row[0].group_index]['label']}' 의 요소가 {len(row)}개여서 상자 너비가 "
                              f"{box_w:.0f} 로 최소 {MIN_BOX_W} 보다 좁음 (요소를 상위 요소로 묶어 상세 도식으로 분리)")
        if _too_large(scale, box_w):
            return [], [], [], float("inf")
        inner_w = box_w - 2 * BOX_PAD_X * scale
        measured = [_box_blocks(d, inner_w, scale) for d in row]
        height = max(m[1] for m in measured)
        for index, draft in enumerate(row):
            boxes.append(Box(draft.node["id"], draft.node["kind"],
                             grid_x + index * (box_w + ARCH_BOX_GAP), y, box_w, height,
                             scale, measured[index][0], draft.rank, draft.order))
        label, label_height = _group_label(groups[row[0].group_index], area.x, y, label_w, scale)
        labels.append(label)
        y += max(height, label_height) + (LAYER_GAP if rank < rank_count - 1 else 0)
    return boxes, labels, [], y


# ---------------------------------------------------------------- 관계선
def _spread(low: float, high: float, index: int, count: int) -> float:
    return low + (index + 1) * (high - low) / (count + 1)


def route_edges(boxes: List[Box], edges: List[PageEdge], horizontal: bool) -> List[Connector]:
    """관계선의 경로를 정한다.

    horizontal 이 참이면 단계가 가로로 이어지는 업무 프로세스 도식이다.
    아래 계산은 진행 방향(main)과 그에 수직인 방향(cross)으로 통일하고
    마지막에 x, y 로 되돌린다.
    """
    by_id = {b.node_id: b for b in boxes}

    def main_low(b: Box) -> float:
        return b.x if horizontal else b.y

    def main_high(b: Box) -> float:
        return b.x + b.w if horizontal else b.y + b.h

    def cross_low(b: Box) -> float:
        return b.y if horizontal else b.x

    def cross_high(b: Box) -> float:
        return b.y + b.h if horizontal else b.x + b.w

    def point(main: float, cross: float) -> Tuple[float, float]:
        return (main, cross) if horizontal else (cross, main)

    ranked = [e for e in edges if abs(by_id[e.source].rank - by_id[e.target].rank) == 1]
    neighbors = [e for e in edges if by_id[e.source].rank == by_id[e.target].rank]

    # 상자의 한 변에 닿는 선이 여럿이면 상대 위치 순서대로 간격을 두어 겹침을 줄인다.
    sides: Dict[Tuple[str, bool], List[Tuple[float, int, bool]]] = {}
    for index, edge in enumerate(ranked):
        source, target = by_id[edge.source], by_id[edge.target]
        forward = target.rank > source.rank
        sides.setdefault((source.node_id, forward), []).append(((cross_low(target) + cross_high(target)) / 2, index, True))
        sides.setdefault((target.node_id, not forward), []).append(((cross_low(source) + cross_high(source)) / 2, index, False))
    ends: Dict[Tuple[int, bool], float] = {}
    for (node_id, _high_side), touching in sides.items():
        box = by_id[node_id]
        for slot, (_other, index, is_source) in enumerate(sorted(touching)):
            ends[(index, is_source)] = _spread(cross_low(box), cross_high(box), slot, len(touching))

    gutters: Dict[int, List[int]] = {}
    for index, edge in enumerate(ranked):
        if abs(ends[(index, True)] - ends[(index, False)]) >= 1:
            gutters.setdefault(min(by_id[edge.source].rank, by_id[edge.target].rank), []).append(index)
    jog: Dict[int, float] = {}
    for rank, indexes in gutters.items():
        low = max(main_high(b) for b in boxes if b.rank == rank) + GUTTER_PAD
        high = min(main_low(b) for b in boxes if b.rank == rank + 1) - GUTTER_PAD
        for slot, index in enumerate(sorted(indexes, key=lambda i: (ends[(i, True)], ends[(i, False)]))):
            jog[index] = _spread(low, high, slot, len(indexes))

    connectors: List[Connector] = []
    for index, edge in enumerate(ranked):
        source, target = by_id[edge.source], by_id[edge.target]
        forward = target.rank > source.rank
        start_main = main_high(source) if forward else main_low(source)
        end_main = main_low(target) if forward else main_high(target)
        start_cross, end_cross = ends[(index, True)], ends[(index, False)]
        if index in jog:
            points = [point(start_main, start_cross), point(jog[index], start_cross),
                      point(jog[index], end_cross), point(end_main, end_cross)]
        else:
            points = [point(start_main, start_cross), point(end_main, start_cross)]
        connectors.append(Connector(points))

    pairs: Dict[frozenset, List[PageEdge]] = {}
    for edge in neighbors:
        pairs.setdefault(frozenset((edge.source, edge.target)), []).append(edge)
    for pair_edges in pairs.values():
        first, second = by_id[pair_edges[0].source], by_id[pair_edges[0].target]
        low = max(main_low(first), main_low(second))
        high = min(main_high(first), main_high(second))
        for slot, edge in enumerate(pair_edges):
            source, target = by_id[edge.source], by_id[edge.target]
            main = _spread(low, high, slot, len(pair_edges))
            if cross_low(target) >= cross_high(source):
                points = [point(main, cross_high(source)), point(main, cross_low(target))]
            else:
                points = [point(main, cross_low(source)), point(main, cross_high(target))]
            connectors.append(Connector(points))
    return connectors


def _overflow_message(number: int, placed: Placed, drafts: List[Draft], area: Area,
                      process: bool, has_stages: bool) -> str:
    """쪽에 담기지 않는 도식의 분량을 줄 수로 알려 준다.

    높이 값만으로는 줄일 분량을 알기 어려우므로 행별 필요 줄 수와 쪽이 담는 줄 수를 함께 적는다.
    """
    lines_of = {box.node_id: sum(len(block.lines) for block in box.blocks) for box in placed[0]}
    # 같은 행의 같은 단계에 놓인 요소는 위아래로 쌓여 줄 수가 합산된다.
    in_cell: Dict[Tuple[int, int], List[str]] = {}
    for draft in drafts:
        cell = (draft.group_index if process else draft.rank, draft.rank if process else draft.order)
        in_cell.setdefault(cell, []).append(draft.node["id"])
    # 쌓인 상자마다 테두리 여백과 상자 사이 간격이 더해지므로 그 높이를 줄 수로 환산하여 합산한다.
    stack_lines = (BOX_OVERHEAD + STACK_GAP) / BODY_LINE_PX
    cells = {cell: sum(lines_of.get(node_id, 0) for node_id in ids) + math.ceil((len(ids) - 1) * stack_lines)
             for cell, ids in in_cell.items()}
    rows = sorted({row for row, _column in cells})
    needed_lines = [max(count for (row, _c), count in cells.items() if row == r) for r in rows]
    gap = LANE_GAP if process else LAYER_GAP
    stage_height = GROUP_SIZE * LINE_HEIGHT + STAGE_GAP_BELOW if has_stages else 0
    def capacity_for(row_count: int) -> int:
        text_height = area.h - stage_height - gap * (row_count - 1) - BOX_OVERHEAD * row_count
        return max(int(text_height // BODY_LINE_PX), 0)
    capacity = capacity_for(len(rows))
    # 행을 줄이는 설계를 고를 수 있게 행이 더 적은 배치의 담기는 줄 수도 알린다.
    fewer_rows = ", ".join(f"행 {count}개 약 {capacity_for(count)}줄" for count in range(1, len(rows)))
    stacked = [", ".join(ids) for ids in in_cell.values() if len(ids) > 1]
    stacked_note = (f" 같은 칸에 쌓여 줄 수가 합산된 요소: {'; '.join(stacked)} (상자 사이의 여백과 간격을 줄 수로 환산하여 포함."
                    " col 이나 그룹을 달리하여 나누거나 하나로 합침)."
                    if stacked else "")
    breakdown = []
    for box in sorted(placed[0], key=lambda b: -lines_of[b.node_id])[:BREAKDOWN_LISTED]:
        by_part: Dict[str, int] = {}
        for block in box.blocks:
            part = ROLE_PART[block.role]
            by_part[part] = by_part.get(part, 0) + len(block.lines)
        parts = ", ".join(f"{part} {count}" for part, count in by_part.items())
        breakdown.append(f"{box.node_id} {lines_of[box.node_id]}줄({parts})")
    # 소수점 아래에서 넘친 경우에도 넘친 사실이 숫자로 드러나게 올림하여 적는다.
    return (f"{number}쪽의 도식 높이가 {math.ceil(placed[3] - area.y)} 로 가용 높이 {area.h:.0f} 를 넘음. "
            f"행별 필요 줄 수는 {', '.join(str(n) for n in needed_lines)} (합계 {sum(needed_lines)}줄) 이고 "
            f"행이 {len(rows)}개인 이 배치에 담기는 합계는 약 {capacity}줄" + (f" ({fewer_rows})" if fewer_rows else "") + ". "
            f"요소별 줄 수: {'; '.join(breakdown)}.{stacked_note} "
            "summary 를 줄이거나 상자에 남길 업무 규칙을 고르고 나머지에 table_only 를 더하거나 관계 label 을 note 로 옮기거나 "
            "headline 을 한 줄로 줄이거나 행의 수를 줄이거나 "
            "요소를 상위 요소로 묶어 상세 도식으로 분리")


def _spare_room_message(number: int, nodes: List[dict], base_bottom: float, area: Area) -> str:
    """글자를 확대하고도 담긴 쪽에 도식에서 생략한 업무 규칙이 있으면 남은 분량을 줄 수로 알려 준다.

    넘침 안내는 줄일 분량만 알리므로 줄인 뒤에 남은 자리는 조판 결과만으로 알기 어렵다.
    남은 자리를 모르면 상자에 담을 수 있는 규칙까지 코드 대응표에만 남아 전달용 파일의 독자가 읽지 못한다.
    base_bottom 은 기본 글자 크기로 배치한 도식의 아래쪽 끝이다.
    """
    hidden = sum(1 for node in nodes for fact in node.get("facts") or [] if fact.get("table_only"))
    spare_lines = int((area.y + area.h - base_bottom) // BODY_LINE_PX)
    if not hidden or spare_lines < 1:
        return ""
    return (f"{number}쪽은 기본 글자 크기에서 약 {spare_lines}줄이 남아 글자를 확대함. 이 쪽의 요소에 table_only 업무 규칙이 "
            f"{hidden}건 있음 (독자가 논의할 규칙은 table_only 를 지워 상자에 표시)")


# ---------------------------------------------------------------- 쪽 조립
def _prepare_drafts(map_data: dict, nodes: List[dict], report: Report, words: Dict[str, str],
                    tree: Dict[Optional[str], List[dict]], child_page: Dict[str, int],
                    edges: List[PageEdge], leaving: Dict[str, List[Tuple[str, str]]],
                    by_id: Dict[str, dict], compact_children: bool = False) -> List[Draft]:
    group_index = {g["id"]: i for i, g in enumerate(map_data["groups"])}
    process = map_data["kind"] == MapKind.PROCESS.value
    drafts = [Draft(node, [], group_index[node["group"]]) for node in nodes]
    if process:
        ranks = sorted({int(d.node.get("col", 0)) for d in drafts})
        for draft in drafts:
            draft.rank = ranks.index(int(draft.node.get("col", 0)))
        for rank in range(len(ranks)):
            column = sorted((d for d in drafts if d.rank == rank), key=lambda d: d.group_index)
            for order, draft in enumerate(column):
                draft.order = order
    else:
        used = sorted({d.group_index for d in drafts})
        for draft in drafts:
            draft.rank = used.index(draft.group_index)
        for rank in range(len(used)):
            row = [d for d in drafts if d.rank == rank]
            row.sort(key=lambda d: (d.node.get("col") or 0, nodes.index(d.node)))
            for order, draft in enumerate(row):
                draft.order = order
    by_node = {d.node["id"]: d for d in drafts}
    for draft in drafts:
        node = draft.node
        draft.paragraphs.append(("label", node["label"], node["id"]))
        draft.paragraphs.append(("summary", node["summary"], ""))
        for fact in node.get("facts") or []:
            # 도식 생략 규칙은 코드 대응표에만 싣는다. text 가 빈 규칙은 대조 오류이며 초안에서는 상자에 싣지 않는다.
            if not fact.get("table_only") and fact.get("text"):
                draft.paragraphs.append(("fact", fact["text"], ""))
        # 식별자만 적은 표기는 독자가 대상을 다시 찾아야 하므로 대상의 이름을 함께 적는다.
        targets_by_label: Dict[str, List[str]] = {}
        for edge in edges:
            if edge.source != node["id"]:
                continue
            if edge.label or not _drawable(draft, by_node[edge.target]):
                forward = by_node[edge.target].rank > draft.rank
                label = edge.label or _default_relation_label(by_id[edge.target], map_data["kind"], words, forward)
                targets_by_label.setdefault(label, []).append(edge.target)
        for label, target_id in leaving.get(node["id"], []):
            label = label or _default_relation_label(by_id[target_id], map_data["kind"], words,
                                                     _forward_across_pages(node["id"], target_id, by_id))
            targets_by_label.setdefault(label, []).append(target_id)
        for label, target_ids in targets_by_label.items():
            names = ", ".join(f"{target_id} {by_id[target_id]['label']}" for target_id in target_ids)
            draft.paragraphs.append(("outcome", f"({label}) {names}", ""))
        if node["id"] in tree:
            # 범위 밖 주체는 상위 요소의 세부 내용이 아니므로 이름 목록에서 뺀다.
            children = [child["label"] for child in tree[node["id"]]
                        if child["kind"] != NodeKind.EXTERNAL.value] or [child["label"] for child in tree[node["id"]]]
            names = ", ".join(children[:MAX_CHILD_NAMES])
            if len(children) > MAX_CHILD_NAMES:
                names = words["and_more"].format(names=names)
            # 쪽 분량이 넘치면 하위 요소의 이름을 생략하고 상세 쪽의 번호만 적는다.
            pattern = words[("detail_compact." if compact_children else "detail.") + map_data["kind"]]
            draft.paragraphs.append(("child", pattern.format(names=names, page=child_page[node["id"]]), ""))
        else:
            tag = _tag_text(node, report, words)
            if tag:
                draft.paragraphs.append(("tag", tag, ""))
    return drafts


def _stamp(report: Report, words: Dict[str, str]) -> str:
    """쪽 하단의 표기. 독자가 도식이 다루는 코드의 범위를 알 수 있게 적는다."""
    stats = report.stats
    if not report.passed or not stats:
        return words["stamp_draft"].format(n=len(report.errors))
    return words["stamp_scope"].format(files=stats["files"], lines=stats["target_lines"],
                                       anchored=stats["anchored_lines"], excluded=stats["excluded_lines"])


def build_page(map_data: dict, number: int, total: int, parent: Optional[dict], nodes: List[dict],
               report: Report, words: Dict[str, str], tree: Dict[Optional[str], List[dict]],
               child_page: Dict[str, int], by_id: Dict[str, dict]) -> Page:
    page = Page(number, parent["id"] if parent else None)
    content_w = PAGE_W - 2 * MARGIN_X
    eyebrow = map_data["title"] if parent is None else f"{map_data['title']} ({parent['id']} {parent['label']})"
    headline = map_data["headline"] if parent is None else parent["headline"]
    # 모델 지침이나 안내 문서에서 옮긴 규칙이 있는 쪽은 그 표기의 뜻을 쪽 위 오른쪽에 싣는다. 도식의 높이를 쓰지 않는 자리이다.
    shown_facts = [str(fact.get("text") or "").lstrip() for node in nodes for fact in node.get("facts") or []
                   if not fact.get("table_only")]
    page_note = ", ".join(words[f"{key}_note"] for key in ("instruction", "guide")
                          if any(text.startswith(words[f"{key}_prefix"]) for text in shown_facts))
    has_instruction = bool(page_note)
    note_w = text_width(page_note, FOOTER_SIZE) / WIDTH_SAFETY if has_instruction else 0.0
    note_on_top = has_instruction and (text_width(eyebrow, EYEBROW_SIZE, True) / WIDTH_SAFETY
                                       + LEGEND_ITEM_GAP + note_w <= content_w)
    eyebrow_w = content_w - note_w - LEGEND_ITEM_GAP if note_on_top else content_w
    page.labels.append(Label("eyebrow", MARGIN_X, MARGIN_TOP, eyebrow_w, EYEBROW_SIZE,
                             [truncate_text(eyebrow, eyebrow_w, EYEBROW_SIZE)], bold=True, color="deep"))
    if note_on_top:
        page.labels.append(Label("legend", MARGIN_X + content_w - note_w, MARGIN_TOP, note_w, FOOTER_SIZE,
                                 [page_note], color="muted", align="right"))
    headline_lines = wrap_text(headline, content_w, HEADLINE_SIZE, True)
    if len(headline_lines) > HEADLINE_MAX_LINES:
        raise LayoutError(f"{number}쪽 headline 이 {len(headline_lines)}줄 (최대 {HEADLINE_MAX_LINES}줄이 되게 문장을 줄임)")
    page.labels.append(Label("headline", MARGIN_X, HEADLINE_Y, content_w, HEADLINE_SIZE,
                             headline_lines, bold=True))
    footer_y = PAGE_H - MARGIN_BOTTOM - FOOTER_SIZE * LINE_HEIGHT
    stamp = _stamp(report, words)
    page.labels.append(Label("footer", MARGIN_X, footer_y, content_w - PAGE_NO_W, FOOTER_SIZE,
                             [stamp], color="muted"))
    page.labels.append(Label("page_no", PAGE_W - MARGIN_X - PAGE_NO_W, footer_y, PAGE_NO_W, FOOTER_SIZE,
                             [f"{number} / {total}"], color="muted", align="right"))
    # 표현이 같은 종류는 범례에 한 번만 싣는다.
    legend_kinds: Dict[KindStyle, List[str]] = {}
    for node in nodes:
        same_look = legend_kinds.setdefault(KIND_STYLE[node["kind"]], [])
        if node["kind"] not in same_look:
            same_look.append(node["kind"])
    legend_h = 0.0
    legend_items: List[Tuple[Optional[str], str]] = []
    if len(legend_kinds) > 1:
        legend_items = [(kinds[0], ", ".join(words[f"kind.{kind}"] for kind in kinds)) for kinds in legend_kinds.values()]
    if has_instruction and not note_on_top:   # 쪽 위에 자리가 없을 때만 범례 줄에 싣는다.
        legend_items.insert(0, (None, page_note))
    if legend_items:
        names = [name for _kind, name in legend_items]
        item_w = [(LEGEND_SWATCH + LEGEND_SWATCH_GAP if kind else 0) + text_width(name, FOOTER_SIZE) / WIDTH_SAFETY
                  for kind, name in legend_items]
        legend_w = sum(item_w) + LEGEND_ITEM_GAP * (len(names) - 1)
        x = PAGE_W - MARGIN_X - PAGE_NO_W - legend_w
        y = footer_y
        if x < MARGIN_X + text_width(stamp, FOOTER_SIZE) / WIDTH_SAFETY + LEGEND_ITEM_GAP:
            # 하단 표기 줄에 자리가 없으면 범례를 한 줄 위에 둔다.
            x, y, legend_h = MARGIN_X, footer_y - LEGEND_H, LEGEND_H
        swatch_y = y + (FOOTER_SIZE * LINE_HEIGHT - LEGEND_SWATCH) / 2
        for (kind, name), width in zip(legend_items, item_w):
            offset = LEGEND_SWATCH + LEGEND_SWATCH_GAP if kind else 0
            if kind:
                page.swatches.append(Swatch(x, swatch_y, LEGEND_SWATCH, kind))
            page.labels.append(Label("legend", x + offset, y, width, FOOTER_SIZE, [name], color="muted"))
            x += width + LEGEND_ITEM_GAP
    top = HEADLINE_Y + len(headline_lines) * HEADLINE_SIZE * HEADLINE_LINE_HEIGHT + HEADLINE_GAP_BELOW
    area = Area(MARGIN_X, top, content_w, footer_y - legend_h - FOOTER_GAP_ABOVE - top)

    edges, leaving = page_edges(map_data, [n["id"] for n in nodes], by_id)
    process = map_data["kind"] == MapKind.PROCESS.value
    stages = list((map_data if parent is None else parent).get("stages") or [])
    has_children = any(tree.get(node["id"]) for node in nodes)
    first_message = ""

    def layout(drafts: List[Draft], scale: float) -> Placed:
        return (_layout_process(drafts, map_data["groups"], stages, area, scale) if process
                else _layout_architecture(drafts, map_data["groups"], area, scale))

    # 넘치는 쪽은 하위 요소의 이름을 생략한 구성으로 한 번 더 배치한다.
    for compact in ((False, True) if has_children else (False,)):
        drafts = _prepare_drafts(map_data, nodes, report, words, tree, child_page, edges, leaving, by_id, compact)
        fits = False
        for scale in SCALES:
            placed = layout(drafts, scale)
            if placed[3] <= area.y + area.h:
                fits = True
                break
        if fits:
            if compact:
                # 이름을 표시하려면 줄일 분량을 함께 알려 시험 조판을 되풀이하지 않게 한다.
                notice(f"{number}쪽은 분량이 넘쳐 상위 요소 상자에서 하위 요소의 이름을 생략하고 상세 쪽 번호만 표기함. "
                       f"이름을 표시한 구성의 분량: {first_message}")
            break
        first_message = first_message or _overflow_message(number, placed, drafts, area, process, bool(any(stages)))
    else:
        raise LayoutError(first_message)
    if not compact and scale > min(SCALES):
        spare_message = _spare_room_message(number, nodes, layout(drafts, min(SCALES))[3], area)
        if spare_message:
            notice(spare_message)
    page.boxes, group_labels, page.rules = placed[:3]
    page.labels.extend(group_labels)
    for text, label in zip(stages, [item for item in group_labels if item.role == "stage"]):
        if text and label.lines and label.lines[0] != text:
            notice(f"{number}쪽의 단계 이름 '{text}' 이 열 너비를 넘어 '{label.lines[0]}' 까지만 표시됨 (이름을 줄임)")
    by_draft = {d.node["id"]: d for d in drafts}
    drawn = [e for e in edges if _drawable(by_draft[e.source], by_draft[e.target])]
    page.connectors = route_edges(page.boxes, drawn, horizontal=process)
    return page


# ---------------------------------------------------------------- 코드 대응표
def _location(file: str, start: int, end: int, symbol: Optional[str], whole: bool,
              words: Dict[str, str]) -> str:
    span = words["whole"] if whole else f"{start}-{end}"
    return f"{file} {span}" + (f" {symbol}" if symbol else "")


def _partial_note(claimed: object, span_lines: object, words: Dict[str, str]) -> str:
    """범위의 일부만 귀속된 위치에 귀속된 줄 수를 덧붙인다. 좁은 위치가 가져간 줄까지 포함된 듯 읽히지 않게 한다."""
    if isinstance(claimed, int) and isinstance(span_lines, int) and 0 <= claimed < span_lines:
        return f" ({words['partial'].format(n=claimed)})"
    return ""


def _evidence_text(entry: object) -> str:
    """근거의 파일, 줄 범위, 식별자를 표의 한 칸에 적는다.

    초안은 대조 오류가 있는 지도로도 조판하므로 형식이 어긋난 근거도 중단 없이 적는다.
    """
    evidence = entry if isinstance(entry, dict) else {}
    lines = evidence.get("lines")
    span = f"{lines[0]}-{lines[1]}" if isinstance(lines, list) and len(lines) == 2 else "-"
    return f"{evidence.get('file', '')} {span} {evidence.get('token', '')}".strip()


def _locations(anchors: List, words: Dict[str, str]) -> List[str]:
    """코드 위치를 표에 적을 문장으로 바꾼다. glob 위치는 파일을 나열하지 않고 한 줄로 적는다."""
    lines: List[str] = []
    glob_files: Dict[str, int] = {}
    for anchor in anchors:
        source = anchor["source"] if isinstance(anchor, dict) else anchor.source
        if source:
            glob_files[source] = glob_files.get(source, 0) + 1
            continue
        if isinstance(anchor, dict):
            lines.append(_location(anchor["file"], anchor["start"], anchor["end"], None, anchor["whole_file"], words)
                         + _partial_note(anchor.get("lines"), anchor.get("span_lines"), words))
        else:
            lines.append(_location(anchor.file, anchor.start, anchor.end, anchor.symbol, anchor.whole_file, words)
                         + _partial_note(anchor.claimed, anchor.span_lines, words))
    return [words["glob_files"].format(pattern=pattern, n=count) for pattern, count in glob_files.items()] + lines


def build_tables(map_data: dict, report: Report, words: Dict[str, str],
                 tree: Dict[Optional[str], List[dict]]) -> List[Table]:
    stats = report.stats
    scope = map_data["scope"]
    summary_rows = [[words["s_result"], words["result_pass"] if report.passed
                     else words["stamp_draft"].format(n=len(report.errors))]]
    if stats:
        scope_text = ", ".join(scope.get("include") or DEFAULT_INCLUDE)
        if scope.get("exclude"):
            scope_text += f" ({words['scope_exclude']}: " + ", ".join(scope["exclude"]) + ")"
        summary_rows += [
            [words["s_scope"], scope_text],
            [words["s_files"], str(stats["files"])],
            [words["s_target"], words["lines_unit"].format(n=stats["target_lines"])],
            [words["s_anchored"], words["lines_unit"].format(n=stats["anchored_lines"])],
            [words["s_excluded"], words["lines_unit"].format(n=stats["excluded_lines"])],
            [words["s_unassigned"], words["lines_unit"].format(n=stats["unassigned_lines"])],
            [words["s_digest"], report.digest[:12]],
        ]
    tables = [Table("summary", words["t_summary"], [words["c_item"], words["c_value"]], [0.3, 0.7], summary_rows)]

    node_rows, node_ids = [], []
    for node in map_data["nodes"]:
        if node["id"] in tree:
            code = words["children"].format(names=", ".join(f"{c['id']} {c['label']}" for c in tree[node["id"]]))
            lines = sum(report.node_lines.get(leaf, 0) for leaf in _leaf_ids(node["id"], tree))
        elif report.node_anchors.get(node["id"]):
            code = "\n".join(_locations(report.node_anchors[node["id"]], words))
            lines = report.node_lines.get(node["id"], 0)
        else:
            code, lines = words["external_note"], 0
        node_rows.append([node["id"], node["label"], words[f"kind.{node['kind']}"], code,
                          words["lines_unit"].format(n=lines)])
        node_ids.append(node["id"])
    tables.append(Table("nodes", words["t_nodes"],
                        [words["c_id"], words["c_node"], words["c_kind"], words["c_code"], words["c_lines"]],
                        [0.08, 0.2, 0.12, 0.5, 0.1], node_rows, node_ids))

    by_id = {n["id"]: n for n in map_data["nodes"]}
    edge_rows = []
    for edge in map_data.get("edges") or []:
        # label 은 상자에 실린 관계의 뜻이고 note 는 코드 대응표에만 싣는 보충 설명이다. 둘 다 있으면 함께 싣는다.
        note = " ".join(str(edge.get(key) or "").strip() for key in ("label", "note")).strip()
        if edge.get("label") and edge.get("note"):
            note = f"{str(edge['label']).strip()}: {str(edge['note']).strip()}"
        if edge.get("table_only"):
            note = f"{note} {words['table_only']}".strip()
        edge_rows.append([f"{edge['from']} {by_id[edge['from']]['label']}", f"{edge['to']} {by_id[edge['to']]['label']}",
                          note, _evidence_text(edge.get("evidence"))])
    if edge_rows:
        tables.append(Table("edges", words["t_edges"],
                            [words["c_from"], words["c_to"], words["c_note"], words["c_evidence"]],
                            [0.2, 0.2, 0.18, 0.42], edge_rows))

    fact_rows = []
    for node in map_data["nodes"]:
        for fact in node.get("facts") or []:
            text = str(fact.get("text") or "")
            if fact.get("table_only"):
                text = f"{text} {words['table_only']}"
            fact_rows.append([f"{node['id']} {node['label']}", text, _evidence_text(fact)])
    if fact_rows:
        tables.append(Table("facts", words["t_facts"],
                            [words["c_node"], words["c_fact"], words["c_evidence"]], [0.2, 0.4, 0.4], fact_rows))

    grouped: Dict[str, Dict[str, object]] = {}
    for entry in report.exclusions:
        if not entry["lines"]:
            continue
        bucket = grouped.setdefault(entry["reason"], {"entries": [], "lines": 0})
        bucket["entries"].append(entry)
        bucket["lines"] += entry["lines"]
    if grouped:
        rows = [[reason, "\n".join(_locations(data["entries"], words)), words["lines_unit"].format(n=data["lines"])]
                for reason, data in grouped.items()]
        tables.append(Table("exclusions", words["t_exclusions"],
                            [words["c_reason"], words["c_code"], words["c_lines"]], [0.3, 0.58, 0.12], rows))
    return tables


def _leaf_ids(node_id: str, tree: Dict[Optional[str], List[dict]]) -> List[str]:
    if node_id not in tree:
        return [node_id]
    return [leaf for child in tree[node_id] for leaf in _leaf_ids(child["id"], tree)]


# ---------------------------------------------------------------- 문서
def _theme(map_data: dict) -> Dict[str, str]:
    """기본 테마에 지도의 theme 값을 덮어쓴다. 형식이 어긋난 값은 조판 전에 오류로 알린다."""
    custom = map_data.get("theme") or {}
    if not isinstance(custom, dict):
        raise CodeMapError("theme 은 객체여야 함 (예: {\"deep\": \"#2E4873\"})")
    theme = dict(DEFAULT_THEME)
    for key, value in custom.items():
        if key not in DEFAULT_THEME:
            continue   # 쓰이지 않는 항목은 조판에 영향을 주지 않는다.
        font = key in THEME_FONT_KEYS
        if not isinstance(value, str) or not (THEME_FONT if font else THEME_COLOR).fullmatch(value):
            expected = ("글꼴 이름에 쓰는 글자(문자, 숫자, 공백, 쉼표, 따옴표, 붙임표, 마침표)만 사용" if font
                        else "'#RRGGBB' 형식의 색상으로 지정")
            raise CodeMapError(f"theme 의 {key} 값 {value!r} 은 조판에 쓸 수 없음 ({expected})")
        theme[key] = value
    return theme


def build_document(map_path: Path, allow_draft: bool = False) -> Tuple[Optional[Document], Report]:
    """코드 지도를 대조한 뒤 조판용 문서로 만든다.

    대조와 조판을 한 번에 수행하여 대조하지 않은 지도가 완성본으로
    조판되는 경우를 없앤다. 대조를 통과하지 못한 지도는 초안을 허용할 때만 문서를 만든다.
    """
    map_data = load_map(map_path)
    report = verify(map_data, map_path)
    if not report.passed and not allow_draft:
        return None, report
    if not report.node_anchors and not report.passed:
        # 형식 오류 단계에서 멈춘 지도는 배치에 필요한 값이 없다.
        raise CodeMapError("코드 지도의 형식 오류를 먼저 해결해야 초안도 조판할 수 있음 (verify_map.py 의 오류 목록 참조)")
    language = map_data.get("language") if map_data.get("language") in TEXT else "ko"
    words = TEXT[language]
    theme = _theme(map_data)
    nodes = map_data["nodes"]
    by_id = {n["id"]: n for n in nodes}
    tree = children_of(nodes)
    specs: List[Tuple[Optional[dict], List[dict]]] = [(None, tree.get(None, []))]
    queue = list(tree.get(None, []))
    while queue:
        node = queue.pop(0)
        if node["id"] in tree:
            specs.append((node, tree[node["id"]]))
            queue.extend(tree[node["id"]])
    child_page = {parent["id"]: index + 1 for index, (parent, _n) in enumerate(specs) if parent}
    node_page = {n["id"]: index + 1 for index, (_p, members) in enumerate(specs) for n in members}
    pages, problems = [], []
    for index, (parent, members) in enumerate(specs):
        # 쪽마다 따로 실패하게 하여 고칠 위치를 한 번에 모두 알린다.
        try:
            pages.append(build_page(map_data, index + 1, len(specs), parent, members, report, words,
                                    tree, child_page, by_id))
        except LayoutError as exc:
            problems.append(str(exc))
    if problems:
        raise LayoutError("\n".join(problems))
    tables = build_tables(map_data, report, words, tree)
    return Document(map_data["title"], language, theme, pages, tables, node_page, report.passed), report
