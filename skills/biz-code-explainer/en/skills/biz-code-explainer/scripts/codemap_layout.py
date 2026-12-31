#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Em Dash Smoker
"""Turn the code map into a list of shapes for each page.

The HTML and PPTX outputs both use the result of this module. Coordinates must be computed
in one place for the diagrams of the two formats to share the same layout.
The coordinate unit is 1/96 inch on a page 1280 wide and 720 high.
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

# ---------------------------------------------------------------- page specification
PAGE_W, PAGE_H = 1280, 720
MARGIN_X, MARGIN_TOP, MARGIN_BOTTOM = 48, 30, 30
EYEBROW_SIZE, HEADLINE_SIZE, FOOTER_SIZE, GROUP_SIZE = 16, 26, 16, 18
HEADLINE_MAX_LINES = 2
HEADLINE_LINE_HEIGHT = 1.25
PAGE_NO_W = 90
BREAKDOWN_LISTED = 12  # number of elements whose line count breakdown is shown in a layout error
BOX_OVERHEAD = 36      # approximate top and bottom padding plus paragraph gaps of one box
HEADLINE_GAP_ABOVE, HEADLINE_GAP_BELOW = 4, 12
FOOTER_GAP_ABOVE = 10    # gap between the bottom of the diagram and the footer
STAGE_GAP_BELOW = 8      # gap between the stage name line and the first row
LABEL_COL_MIN_W, LABEL_COL_MAX_W, LABEL_COL_GAP = 80, 150, 18
RANK_GAP = 44            # gap between stages for relation lines in a process diagram
LAYER_GAP = 36           # gap between layers for relation lines in an architecture diagram
LANE_GAP = 20            # gap between responsible parties in a process diagram
STACK_GAP = 10           # gap between boxes stacked in one cell
ARCH_BOX_GAP = 24        # gap between boxes of the same layer in an architecture diagram
MIN_BOX_W, MAX_PROCESS_BOX_W = 150, 420
MIN_CHARS_PER_LINE = 11   # full-width characters that must fit in one summary line even when text is enlarged
BOX_PAD_X, BOX_PAD_Y = 14, 8
LEGEND_H, LEGEND_SWATCH, LEGEND_ITEM_GAP = 28, 16, 24
LEGEND_SWATCH_GAP = 8    # gap between a legend swatch and its name
GUTTER_PAD = 9
LINE_HEIGHT = 1.3
SCALES = (1.3, 1.25, 1.2, 1.15, 1.1, 1.05, 1.0)   # tried from the largest, and the first that fits the page is used
# Height of the headline on diagram pages and of the table title on code reference table pages. Both outputs use the same value.
HEADLINE_Y = MARGIN_TOP + EYEBROW_SIZE * LINE_HEIGHT + HEADLINE_GAP_ABOVE

# ---------------------------------------------------------------- text width estimation
# Approximate widths (em) for wrapping lines without a font file. Korean and Chinese characters are full width.
EM_WIDE, EM_SPACE, EM_UPPER, EM_LOWER, EM_DIGIT, EM_NARROW, EM_OTHER = 0.96, 0.30, 0.68, 0.55, 0.58, 0.32, 0.60
NARROW_CHARS = set("ilI.,:;'|!()[]{}jtf")
SCRIPT_SWITCH_EM = 0.2   # some renderers add a gap where Korean and Latin text meet
BOLD_FACTOR = 1.05
WIDTH_SAFETY = 0.96      # allowance for fonts that are wider than the estimate
SOFT_BREAK_AFTER = "_./:-"

# Theme values are written to HTML, SVG and PPTX as they are. Colors accept only '#RRGGBB', which both outputs read,
# and fonts accept only characters used in font names, so that no other content gets into the output.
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
BODY_LINE_PX = ROLE_STYLE["summary"].size * LINE_HEIGHT   # basis for converting height to lines in volume messages


# Paragraphs that can appear several times in a box (business rules, relations) are shown as a list. Lines after the first are indented
# by the bullet width so that line starts show where each item begins. The summary and code location appear once per box, so they get no bullet.
BULLET = "•"
BULLET_ROLES = ("fact", "outcome")
BULLET_INDENT_EM = 0.7


def bullet_indent(size: float) -> float:
    return BULLET_INDENT_EM * size


# Names of paragraph kinds used when a layout error shows the line count breakdown
ROLE_PART = {"label": "name", "summary": "summary", "fact": "rules", "outcome": "relations", "tag": "location", "child": "children"}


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
MAX_CHILD_NAMES = 3      # number of child element names written in a parent element box


class LayoutError(CodeMapError):
    """Raised when the diagram does not fit the page. Fix it by changing the code map."""


# ---------------------------------------------------------------- shapes
@dataclass
class TextBlock:
    role: str
    lines: List[str]     # lines split in advance by estimated text width (for SVG)
    text: str = ""       # the sentence before splitting (for PPTX, where the renderer wraps lines itself)
    prefix: str = ""     # element identifier at the start of the first line
    bullet: bool = False  # for a list item, put a bullet in front and indent every line by the bullet width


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
    y: float             # top edge of the first line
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
    fractions: List[float]          # column width ratios
    rows: List[List[str]]
    row_ids: List[Optional[str]] = field(default_factory=list)


@dataclass
class Document:
    title: str
    language: str
    theme: Dict[str, str]
    pages: List[Page]
    tables: List[Table]
    node_page: Dict[str, int]       # page number where each element is drawn
    verified: bool


# ---------------------------------------------------------------- text calculation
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
    """Report an adjustment the author should know about on standard error while rendering goes on."""
    print(f"Note: {message}", file=sys.stderr)

COMPACT_SYMBOL_CHARS = 32
SYMBOL_KEYWORDS = frozenset("def fn func function class struct interface enum const let var async await export default "
                            "public private protected static final void return new if for while "
                            "pub crate unsafe extern impl trait mod fun suspend override virtual inline abstract internal mut dyn".split())
FILE_LIKE_SUFFIXES = frozenset(LANGUAGE_BY_SUFFIX) | {".md", ".txt", ".json", ".yaml", ".yml", ".toml", ".xml", ".html", ".css", ".csv"}


def _split_long_word(word: str, limit: float, size: float, bold: bool) -> List[str]:
    """Split a word longer than one line. Splits after a separator in the identifier first."""
    pieces, current = [], ""
    for ch in word:
        if current and text_width(current + ch, size, bold) > limit:
            cut = max((current.rfind(c) for c in SOFT_BREAK_AFTER), default=-1)
            # An identifier without separators is split before an uppercase letter that follows a lowercase one (the camelCase boundary).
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
    # If the last piece is only a few characters, as with 'folder/' and '**', split again at the last separator of the piece before it.
    if len(pieces) >= 2 and len(pieces[-1]) <= SHORT_TAIL_CHARS:
        previous = pieces[-2]
        # Paths are split at a folder boundary, or at another separator if there is none.
        cut = previous[:-1].rfind("/")
        if cut <= 0:
            cut = max((previous[:-1].rfind(c) for c in SOFT_BREAK_AFTER), default=-1)
        moved = previous[cut + 1:] + pieces[-1]
        if cut > 0 and text_width(moved, size, bold) <= limit:
            pieces[-2:] = [previous[:cut + 1], moved]
    return pieces


def wrap_text(text: str, width: float, size: float, bold: bool = False) -> List[str]:
    """Wrap lines by word. A line breaks inside a word only if the word is longer than one line."""
    limit = width * WIDTH_SAFETY
    lines: List[str] = []
    current = ""
    # Words joined by a no-break space ('+2 more' and so on) count as one word. str.split() also splits at that space, so the split is done separately.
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


# ---------------------------------------------------------------- page preparation
@dataclass
class PageEdge:
    source: str
    target: str
    label: str = ""


@dataclass
class Draft:
    """A box before its coordinates are set. Holds the content and cell position needed for layout."""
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
    """Find the element that represents an end of a relation on this page.

    An external party is not part of its parent element, so it is not replaced by the parent.
    """
    if by_id[node_id].get("kind") == NodeKind.EXTERNAL.value:
        return node_id if node_id in on_page else None
    return next((a for a in _ancestors(node_id, by_id) if a in on_page), None)


def page_edges(map_data: dict, page_ids: List[str], by_id: Dict[str, dict]
               ) -> Tuple[List[PageEdge], Dict[str, List[Tuple[str, str]]]]:
    """Find the relations to draw on the page and the relations that leave the page.

    A relation between child elements is shown in the parent diagram as a relation between the parents.
    """
    on_page = set(page_ids)
    edges: Dict[Tuple[str, str], PageEdge] = {}
    labels: Dict[Tuple[str, str], List[str]] = {}
    leaving: Dict[str, List[Tuple[str, str]]] = {}   # per element: (relation label, id of the target off the page)
    for edge in map_data.get("edges") or []:
        if edge.get("table_only"):
            continue   # Relations left out of the diagram appear only in the code reference tables.
        source = _on_page(edge["from"], by_id, on_page)
        target = _on_page(edge["to"], by_id, on_page)
        if source is None:
            continue
        to_external = by_id[edge["to"]].get("kind") == NodeKind.EXTERNAL.value
        if target is None and to_external and source != edge["from"]:
            # A relation with an external party that exists only on a detail page is shown only on the page that holds the source element directly and on the page of that party.
            # On a page where the source is folded into its parent, it is left out so that it does not look like a relation with the parent element of that party.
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
        # When several child relations merge into one parent relation, the label is kept if they all share it.
        distinct = set(labels[key])
        edge.label = distinct.pop() if len(distinct) == 1 else ""
    return list(edges.values()), leaving


def _symbol_label(symbol: str) -> str:
    """Choose the identifier text for the code location of a box. A long code fragment is shortened to one name that represents it."""
    # File names such as 'review.md' are shown whole.
    file_like = Path(symbol).suffix.lower() in FILE_LIKE_SUFFIXES
    dotted = re.fullmatch(r"[\w.$]+", symbol) and not file_like
    # Only the dot in a segment after a capitalized type name, as in 'Class.method', and in an assembly local label ('.loop') is shortened.
    # File names ('xv6.img' and so on), calls with a module or variable in front ('json.loads' and so on) and setting keys with many segments
    # stay as they are, because the leading segments tell the target.
    if dotted and symbol.count(".") == 1 and (symbol[:1].isupper() or symbol.startswith(".")):
        return symbol.split(".")[-1]
    # Identifiers made of words and spaces ('fn run', document section titles and so on) and short fragments without spaces ('/api/extra/abort' and so on) are shown as they are.
    plain = re.fullmatch(r"[\w \-]+", symbol)
    compact = " " not in symbol.strip() and len(symbol) <= COMPACT_SYMBOL_CHARS
    if dotted or plain or compact:
        return symbol
    # For other code fragments ('Task(priority: .background)' and so on), use the name before the parenthesis, or else the first word that is not a keyword.
    fragment = re.sub(r"^\s*func\s*\([^)]*\)\s*", "func ", symbol)   # The receiver in Go is not the name.
    called = [word for word in re.findall(r"([A-Za-z_]\w*)\s*\(", fragment) if word.lower() not in SYMBOL_KEYWORDS]
    words_in = [word for word in re.findall(r"[A-Za-z_]\w*", fragment) if word.lower() not in SYMBOL_KEYWORDS]
    leading = re.search(r"[A-Za-z_]\w*", symbol)
    return (called or words_in or [leading.group(0) if leading else symbol])[0]


def _tag_text(node: dict, report: Report, words: Dict[str, str]) -> str:
    anchors = report.node_anchors.get(node["id"]) or []
    if not anchors:
        return ""
    first = anchors[0]
    # One glob location resolves to several files, so the rest is counted by the number of locations written in the map.
    others = len({a.source or (a.file, a.start, a.end) for a in anchors}) - 1
    if first.source:
        return first.source + (" " + words["more"].format(n=others) if others else "")
    # A tag attached to the file name with '#' is left out of the box, and the code reference tables show the full path.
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
    """Decide whether a target on another page belongs to a later stage. Compares the stage order at the level where the parents of the two elements split."""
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
    """Text for a relation without a label inside a box. Shared functions and data stores are used and are not a next step."""
    if target["kind"] == NodeKind.EXTERNAL.value:
        return words["next.external"]   # People and systems outside the scope are neither steps nor components.
    uses = map_kind == MapKind.ARCHITECTURE.value or target["kind"] in (NodeKind.SUPPORT.value, NodeKind.STORE.value)
    if uses:
        return words["next.architecture"]
    # A relation to the same or an earlier stage is not a sequence, so it is not written as a next step.
    return words["next.process"] if forward else words["next.other"]


def _drawable(a: Draft, b: Draft) -> bool:
    """Draw lines only between neighboring stages or layers and between adjacent boxes in the same stage."""
    if abs(a.rank - b.rank) == 1:
        return True
    return a.rank == b.rank and abs(a.order - b.order) == 1


# ---------------------------------------------------------------- layout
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
    """Width of the group name column. Short names narrow the column and give the width back to the boxes."""
    widest = max(text_width(groups[d.group_index]["label"], GROUP_SIZE * scale, True) for d in drafts)
    return min(LABEL_COL_MAX_W, max(LABEL_COL_MIN_W, widest / WIDTH_SAFETY + 2))


Placed = Tuple[List[Box], List[Label], List[Rule], float]   # the last value is the bottom of the diagram


def _group_label(group: dict, x: float, y: float, label_w: float, scale: float) -> Tuple[Label, float]:
    """Return the group name placed at the left of a row and the height it takes from the top of the row.

    A name of several lines that runs lower than the boxes would overlap the name of the next row, so the row height also takes this height into account.
    """
    size = GROUP_SIZE * scale
    lines = wrap_text(group["label"], label_w, size, True)
    label = Label("group", x, y + BOX_PAD_Y * scale, label_w, size, lines, bold=True, color="deep")
    return label, BOX_PAD_Y * scale + len(lines) * size * LINE_HEIGHT


def _too_large(scale: float, box_w: float) -> bool:
    """Decide whether the scale makes text so large for the box width that lines wrap too often."""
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
        raise LayoutError(f"{rank_count} stages make the box width {box_w:.0f}, below the minimum of {MIN_BOX_W} "
                          "(reduce the number of stages, or group elements under a parent and split them into a detail diagram)")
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
            raise LayoutError(f"layer '{groups[row[0].group_index]['label']}' has {len(row)} elements, which makes the box width "
                              f"{box_w:.0f}, below the minimum of {MIN_BOX_W} (group elements under a parent and split them into a detail diagram)")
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


# ---------------------------------------------------------------- relation lines
def _spread(low: float, high: float, index: int, count: int) -> float:
    return low + (index + 1) * (high - low) / (count + 1)


def route_edges(boxes: List[Box], edges: List[PageEdge], horizontal: bool) -> List[Connector]:
    """Decide the paths of relation lines.

    If horizontal is true, the diagram is a process diagram whose stages run left to right.
    The calculation below uses one direction of travel (main) and one perpendicular to it (cross),
    and converts back to x and y at the end.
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

    # If several lines meet one side of a box, space them in order of relative position to reduce overlap.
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
    """Report the volume of a diagram that does not fit the page as a number of lines.

    A height alone does not tell how much to cut, so the message gives the lines needed by each row and the lines the page holds.
    """
    lines_of = {box.node_id: sum(len(block.lines) for block in box.blocks) for box in placed[0]}
    # Elements in the same stage of the same row are stacked, so their line counts add up.
    in_cell: Dict[Tuple[int, int], List[str]] = {}
    for draft in drafts:
        cell = (draft.group_index if process else draft.rank, draft.rank if process else draft.order)
        in_cell.setdefault(cell, []).append(draft.node["id"])
    # Each stacked box adds its padding and the gap between boxes, so that height is converted to lines and added.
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
    # Also report how many lines layouts with fewer rows hold, so that a design with fewer rows can be chosen.
    fewer_rows = ", ".join(f"about {capacity_for(count)} lines with {count} rows" for count in range(1, len(rows)))
    stacked = [", ".join(ids) for ids in in_cell.values() if len(ids) > 1]
    stacked_note = (f" Elements stacked in one cell, whose line counts add up: {'; '.join(stacked)} (padding and gaps between boxes included as lines."
                    " Move them to a different col or group, or merge them)."
                    if stacked else "")
    breakdown = []
    for box in sorted(placed[0], key=lambda b: -lines_of[b.node_id])[:BREAKDOWN_LISTED]:
        by_part: Dict[str, int] = {}
        for block in box.blocks:
            part = ROLE_PART[block.role]
            by_part[part] = by_part.get(part, 0) + len(block.lines)
        parts = ", ".join(f"{part} {count}" for part, count in by_part.items())
        breakdown.append(f"{box.node_id} {lines_of[box.node_id]} lines ({parts})")
    # Rounded up so that an overflow of less than one unit still shows in the numbers.
    return (f"page {number}: the diagram height of {math.ceil(placed[3] - area.y)} exceeds the available height of {area.h:.0f}. "
            f"Lines needed by row: {', '.join(str(n) for n in needed_lines)} (total {sum(needed_lines)} lines). "
            f"This layout of {len(rows)} rows holds about {capacity} lines in total" + (f" ({fewer_rows})" if fewer_rows else "") + ". "
            f"Lines by element: {'; '.join(breakdown)}.{stacked_note} "
            "Shorten summary, choose the business rules to keep in the box and add table_only to the rest, move a relation label to note, "
            "cut headline to one line, reduce the number of rows, "
            "or group elements under a parent and split them into a detail diagram")


def _spare_room_message(number: int, nodes: List[dict], base_bottom: float, area: Area) -> str:
    """If a page fits with enlarged text but leaves business rules out of the diagram, report the spare space as a number of lines.

    The overflow message tells only how much to cut, so the space left after cutting is hard to see from the output alone.
    Without it, rules that would fit in a box stay only in the code reference tables, and readers of the delivery file never see them.
    base_bottom is the bottom of the diagram laid out at the base text size.
    """
    hidden = sum(1 for node in nodes for fact in node.get("facts") or [] if fact.get("table_only"))
    spare_lines = int((area.y + area.h - base_bottom) // BODY_LINE_PX)
    if not hidden or spare_lines < 1:
        return ""
    return (f"page {number} had about {spare_lines} lines to spare at the base text size, so the text was enlarged. The elements on this page have "
            f"{hidden} table_only business rules (to show a rule readers will discuss, remove its table_only)")


# ---------------------------------------------------------------- page assembly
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
            # Rules left out of the diagram appear only in the code reference tables. A rule with empty text is a verification error, and a draft does not put it in the box.
            if not fact.get("table_only") and fact.get("text"):
                draft.paragraphs.append(("fact", fact["text"], ""))
        # An identifier alone makes readers search for the target again, so the name of the target is written with it.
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
            # A party outside the scope is not part of the parent element, so it is left out of the name list.
            children = [child["label"] for child in tree[node["id"]]
                        if child["kind"] != NodeKind.EXTERNAL.value] or [child["label"] for child in tree[node["id"]]]
            names = ", ".join(children[:MAX_CHILD_NAMES])
            if len(children) > MAX_CHILD_NAMES:
                names = words["and_more"].format(names=names)
            # If the page overflows, the names of child elements are left out and only the detail page number is written.
            pattern = words[("detail_compact." if compact_children else "detail.") + map_data["kind"]]
            draft.paragraphs.append(("child", pattern.format(names=names, page=child_page[node["id"]]), ""))
        else:
            tag = _tag_text(node, report, words)
            if tag:
                draft.paragraphs.append(("tag", tag, ""))
    return drafts


def _stamp(report: Report, words: Dict[str, str]) -> str:
    """Footer of the page. It tells readers which code the diagram covers."""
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
    # On a page with rules taken from model instructions or guide documents, the meaning of the mark is shown at the top right, where it takes no diagram height.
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
        raise LayoutError(f"page {number}: headline takes {len(headline_lines)} lines (shorten it to at most {HEADLINE_MAX_LINES} lines)")
    page.labels.append(Label("headline", MARGIN_X, HEADLINE_Y, content_w, HEADLINE_SIZE,
                             headline_lines, bold=True))
    footer_y = PAGE_H - MARGIN_BOTTOM - FOOTER_SIZE * LINE_HEIGHT
    stamp = _stamp(report, words)
    page.labels.append(Label("footer", MARGIN_X, footer_y, content_w - PAGE_NO_W, FOOTER_SIZE,
                             [stamp], color="muted"))
    page.labels.append(Label("page_no", PAGE_W - MARGIN_X - PAGE_NO_W, footer_y, PAGE_NO_W, FOOTER_SIZE,
                             [f"{number} / {total}"], color="muted", align="right"))
    # Kinds that look the same appear in the legend once.
    legend_kinds: Dict[KindStyle, List[str]] = {}
    for node in nodes:
        same_look = legend_kinds.setdefault(KIND_STYLE[node["kind"]], [])
        if node["kind"] not in same_look:
            same_look.append(node["kind"])
    legend_h = 0.0
    legend_items: List[Tuple[Optional[str], str]] = []
    if len(legend_kinds) > 1:
        legend_items = [(kinds[0], ", ".join(words[f"kind.{kind}"] for kind in kinds)) for kinds in legend_kinds.values()]
    if has_instruction and not note_on_top:   # Goes in the legend line only if there is no room at the top.
        legend_items.insert(0, (None, page_note))
    if legend_items:
        names = [name for _kind, name in legend_items]
        item_w = [(LEGEND_SWATCH + LEGEND_SWATCH_GAP if kind else 0) + text_width(name, FOOTER_SIZE) / WIDTH_SAFETY
                  for kind, name in legend_items]
        legend_w = sum(item_w) + LEGEND_ITEM_GAP * (len(names) - 1)
        x = PAGE_W - MARGIN_X - PAGE_NO_W - legend_w
        y = footer_y
        if x < MARGIN_X + text_width(stamp, FOOTER_SIZE) / WIDTH_SAFETY + LEGEND_ITEM_GAP:
            # If the footer line has no room, the legend goes one line above it.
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

    # An overflowing page is laid out once more without the names of child elements.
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
                # Report also how much to cut to show the names, so that trial renderings are not repeated.
                notice(f"page {number} overflowed, so parent element boxes leave out child element names and show only the detail page number. "
                       f"Volume of the layout with names: {first_message}")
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
            notice(f"page {number}: the stage name '{text}' exceeds the column width and is shown only up to '{label.lines[0]}' (shorten the name)")
    by_draft = {d.node["id"]: d for d in drafts}
    drawn = [e for e in edges if _drawable(by_draft[e.source], by_draft[e.target])]
    page.connectors = route_edges(page.boxes, drawn, horizontal=process)
    return page


# ---------------------------------------------------------------- code reference tables
def _location(file: str, start: int, end: int, symbol: Optional[str], whole: bool,
              words: Dict[str, str]) -> str:
    span = words["whole"] if whole else f"{start}-{end}"
    return f"{file} {span}" + (f" {symbol}" if symbol else "")


def _partial_note(claimed: object, span_lines: object, words: Dict[str, str]) -> str:
    """Add the number of assigned lines to a location that is only partly assigned, so that it does not read as if it included lines taken by a narrower location."""
    if isinstance(claimed, int) and isinstance(span_lines, int) and 0 <= claimed < span_lines:
        return f" ({words['partial'].format(n=claimed)})"
    return ""


def _evidence_text(entry: object) -> str:
    """Write the file, line range and identifier of an evidence entry in one table cell.

    Drafts are also rendered from maps with verification errors, so malformed evidence is written without stopping.
    """
    evidence = entry if isinstance(entry, dict) else {}
    lines = evidence.get("lines")
    span = f"{lines[0]}-{lines[1]}" if isinstance(lines, list) and len(lines) == 2 else "-"
    return f"{evidence.get('file', '')} {span} {evidence.get('token', '')}".strip()


def _locations(anchors: List, words: Dict[str, str]) -> List[str]:
    """Turn a code location into text for a table. A glob location is written on one line without listing its files."""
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
        # label is the meaning of the relation shown in the box, and note is an extra explanation shown only in the code reference tables. If both exist, both are listed.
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


# ---------------------------------------------------------------- document
def _theme(map_data: dict) -> Dict[str, str]:
    """Overwrite the default theme with the theme values in the map. A malformed value is reported as an error before rendering."""
    custom = map_data.get("theme") or {}
    if not isinstance(custom, dict):
        raise CodeMapError("theme must be an object (example: {\"deep\": \"#2E4873\"})")
    theme = dict(DEFAULT_THEME)
    for key, value in custom.items():
        if key not in DEFAULT_THEME:
            continue   # Unused entries do not affect rendering.
        font = key in THEME_FONT_KEYS
        if not isinstance(value, str) or not (THEME_FONT if font else THEME_COLOR).fullmatch(value):
            expected = ("use only characters found in font names: letters, digits, spaces, commas, quotes, hyphens and periods" if font
                        else "write a color as '#RRGGBB'")
            raise CodeMapError(f"theme value {key} = {value!r} cannot be used for rendering ({expected})")
        theme[key] = value
    return theme


def build_document(map_path: Path, allow_draft: bool = False) -> Tuple[Optional[Document], Report]:
    """Verify the code map and build the document for rendering.

    Verification and rendering run together, so that an unverified map is never rendered as a final version.
    For a map that fails verification, a document is built only if drafts are allowed.
    """
    map_data = load_map(map_path)
    report = verify(map_data, map_path)
    if not report.passed and not allow_draft:
        return None, report
    if not report.node_anchors and not report.passed:
        # A map that stopped at the format check lacks the values needed for layout.
        raise CodeMapError("fix the format errors in the code map before rendering a draft (see the error list of verify_map.py)")
    language = map_data.get("language") if map_data.get("language") in TEXT else "en"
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
        # Each page fails separately, so that every location to fix is reported at once.
        try:
            pages.append(build_page(map_data, index + 1, len(specs), parent, members, report, words,
                                    tree, child_page, by_id))
        except LayoutError as exc:
            problems.append(str(exc))
    if problems:
        raise LayoutError("\n".join(problems))
    tables = build_tables(map_data, report, words, tree)
    return Document(map_data["title"], language, theme, pages, tables, node_page, report.passed), report
