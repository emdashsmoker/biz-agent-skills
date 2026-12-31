#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Em Dash Smoker
"""코드 지도를 원본 코드와 대조한다.

도식 요소와 코드의 양방향 대응을 기계적으로 확인한다.
  요소에서 코드 방향: 모든 코드 위치가 실재하고 표기한 식별자가 그 줄에 있다.
  코드에서 요소 방향: 범위의 모든 대상 줄이 요소 하나에 귀속되거나 제외 목록에 있다.

사용법:
  python verify_map.py <코드 지도.json> [--hints] [--json]
종료 코드: 0 통과, 1 미통과, 2 입력 오류
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

sys.dont_write_bytecode = True   # 스킬 폴더에 실행 부산물을 남기지 않는다.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from codemap_core import (code_only, definition_name_at,  # noqa: E402
                          CodeMapError, ScopeFiles, SourceFile, collect_files, tolerant_output,
                          glob_to_regex, load_map, merge_ranges, scope_from_map, untagged_name)
from inventory import python_definitions  # noqa: E402
from text_hints import ADVICE, find_text_hints  # noqa: E402

MAX_LISTED_FINDINGS = 40
MAX_PRINTED_FINDING_CHARS = 420   # 화면에 적는 항목 하나의 길이. 넘는 부분은 --json 출력에서 확인한다
PREVIEW_CHARS = 60
NEARBY_LINES = 5                  # 식별자가 표기한 줄에 없을 때 함께 살피는 앞뒤 줄 수
MIN_REFERENCE_NAME_CHARS = 3      # 이보다 짧은 이름은 다른 낱말의 조각으로 흔히 나와 언급의 단서가 되지 않는다
TEXT_HINT_PREFIX = "H-TEXT"
REST_HINT_CODE, EDGE_HINT_CODE, CONDITIONAL_HINT_CODE = "H-REST", "H-EDGE-CANDIDATE", "H-CONDITIONAL"
ANY_FILE = "*"   # 해석하지 못한 위치의 파일을 정할 수 없음을 나타내는 표기
STAGE_HINT_CODE = "H-STAGES"
FORMAT_ERROR_CODE = "E-FORMAT"
ID_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9._-]{0,7}$")
EXIT_PASS, EXIT_FAIL, EXIT_INPUT_ERROR = 0, 1, 2


class MapKind(str, Enum):
    PROCESS = "process"
    ARCHITECTURE = "architecture"


class NodeKind(str, Enum):
    STEP = "step"
    DECISION = "decision"
    COMPONENT = "component"
    STORE = "store"
    INTERFACE = "interface"
    SUPPORT = "support"
    EXTERNAL = "external"


class Severity(str, Enum):
    ERROR = "오류"
    HINT = "참고"


@dataclass
class Finding:
    code: str
    severity: Severity
    message: str


@dataclass
class ResolvedAnchor:
    file: str
    start: int
    end: int
    symbol: Optional[str] = None
    whole_file: bool = False
    tier: int = 0        # 0 줄 범위나 정의, 1 파일 전체, 2 glob
    source: str = ""     # glob 위치의 원래 표기
    claimed: int = -1    # 이 위치에서 실제로 귀속된 줄 수. 귀속 전에는 -1
    span_lines: int = -1  # 이 위치의 범위에 있는 대상 줄 수


@dataclass
class Report:
    findings: List[Finding] = field(default_factory=list)
    digest: str = ""
    stats: Dict[str, object] = field(default_factory=dict)
    node_anchors: Dict[str, List[ResolvedAnchor]] = field(default_factory=dict)
    node_lines: Dict[str, int] = field(default_factory=dict)
    exclusions: List[Dict[str, object]] = field(default_factory=list)
    # 위치가 해석되지 않은 요소와 그 위치의 파일. 범위 밖 파일이나 glob 처럼 파일을 정할 수 없으면 ANY_FILE 로 적는다.
    # 그 파일을 근거로 한 규칙 오류가 위치 오류에서 비롯됨을 알리는 데 쓴다.
    unresolved_nodes: Dict[str, Set[str]] = field(default_factory=dict)

    @property
    def errors(self) -> List[Finding]:
        return [f for f in self.findings if f.severity is Severity.ERROR]

    @property
    def hints(self) -> List[Finding]:
        return [f for f in self.findings if f.severity is Severity.HINT]

    @property
    def passed(self) -> bool:
        return not self.errors

    def error(self, code: str, message: str) -> None:
        self.findings.append(Finding(code, Severity.ERROR, message))

    def hint(self, code: str, message: str) -> None:
        self.findings.append(Finding(code, Severity.HINT, message))


def children_of(nodes: List[dict]) -> Dict[Optional[str], List[dict]]:
    tree: Dict[Optional[str], List[dict]] = {}
    for node in nodes:
        tree.setdefault(node.get("parent"), []).append(node)
    return tree


def is_leaf(node: dict, tree: Dict[Optional[str], List[dict]]) -> bool:
    return node["id"] not in tree


# ---------------------------------------------------------------- 형식 점검

def _check_shapes(map_data: dict, report: Report) -> bool:
    """항목의 형을 확인한다. 이후 점검과 조판은 목록, 객체, 문자열이라는 전제로 값을 읽는다.

    객체 자리에 문자열을 적거나 목록 자리에 객체 하나를 적은 지도는 여기서 오류로 알린다.
    """
    before = len(report.errors)

    def text_items(owner: dict, keys: Tuple[str, ...], where: str) -> None:
        for key in keys:
            if owner.get(key) is not None and not isinstance(owner[key], str):
                report.error(FORMAT_ERROR_CODE, f"{where}{key} 는 문자열이어야 함")

    def text_list(owner: dict, key: str, where: str) -> None:
        value = owner.get(key)
        if value is not None and not (isinstance(value, list) and all(isinstance(item, str) for item in value)):
            report.error(FORMAT_ERROR_CODE, f"{where}{key} 는 문자열의 목록이어야 함")

    def object_list(owner: dict, key: str, where: str) -> List[dict]:
        value = owner.get(key)
        if value is None:
            return []
        if not (isinstance(value, list) and all(isinstance(item, dict) for item in value)):
            report.error(FORMAT_ERROR_CODE, f"{where}{key} 는 객체의 목록이어야 함 (항목마다 중괄호로 감싼 형태)")
            return []
        return value

    text_items(map_data, ("title", "headline"), "최상위 ")
    text_list(map_data, "stages", "최상위 ")
    for index, group in enumerate(object_list(map_data, "groups", "최상위 ")):
        text_items(group, ("id", "label"), f"groups {index + 1}번째 항목의 ")
    for index, node in enumerate(object_list(map_data, "nodes", "최상위 ")):
        where = f"nodes {index + 1}번째 항목의 "
        text_items(node, ("id", "label", "summary", "headline", "parent"), where)
        text_list(node, "stages", where)
        object_list(node, "anchors", where)
        for fact in object_list(node, "facts", where):
            text_items(fact, ("text",), where + "facts 항목의 ")
    for index, edge in enumerate(object_list(map_data, "edges", "최상위 ")):
        text_items(edge, ("from", "to"), f"edges {index + 1}번째 항목의 ")
    object_list(map_data, "exclusions", "최상위 ")
    return len(report.errors) == before


def check_structure(map_data: dict, report: Report) -> bool:
    """이후 점검이 전제하는 형식을 확인한다. 형식 오류가 있으면 False."""
    if not _check_shapes(map_data, report):
        return False
    before = len(report.errors)
    if map_data.get("kind") not in [k.value for k in MapKind]:
        report.error("E-KIND", "kind 는 process 또는 architecture 여야 함")
    for key in ("title", "headline"):
        if not str(map_data.get(key) or "").strip():
            report.error("E-FIELD", f"최상위 {key} 가 비어 있음")
    groups = map_data.get("groups") or []
    group_ids = [g.get("id") for g in groups]
    if not groups:
        report.error("E-GROUP", "groups 가 비어 있음")
    elif any(not g.get("id") for g in groups):
        report.error("E-GROUP", "groups 에 id 가 없는 항목이 있음 (다른 종류의 항목이 섞였는지 지도의 구조를 확인)")
    elif any(not str(g.get("label") or "").strip() for g in groups):
        # 그룹 이름은 행의 왼쪽에 표시되므로 없으면 조판할 수 없다.
        unnamed = [g["id"] for g in groups if not str(g.get("label") or "").strip()]
        report.error("E-GROUP", f"groups 에 label 이 비어 있는 항목이 있음: {', '.join(unnamed)}")
    elif len(set(group_ids)) != len(group_ids):
        duplicated = sorted({str(g) for g in group_ids if group_ids.count(g) > 1})
        report.error("E-GROUP", f"groups 의 id 가 중복됨: {', '.join(duplicated)}")
    nodes = map_data.get("nodes") or []
    if not nodes:
        report.error("E-NODE", "nodes 가 비어 있음")
    seen: Set[str] = set()
    for node in nodes:
        node_id = str(node.get("id") or "")
        if not ID_PATTERN.match(node_id):
            report.error("E-NODE-ID", f"요소 id '{node_id}' 는 영문자로 시작하는 8자 이내 영문, 숫자, 점, 밑줄, 붙임표여야 함")
            continue
        if node_id in seen:
            report.error("E-NODE-ID", f"요소 id '{node_id}' 중복")
        seen.add(node_id)
        for key in ("label", "summary"):
            if not str(node.get(key) or "").strip():
                report.error("E-NODE-FIELD", f"요소 {node_id}: {key} 가 비어 있음")
        if node.get("kind") not in [k.value for k in NodeKind]:
            report.error("E-NODE-KIND", f"요소 {node_id}: kind '{node.get('kind')}' 는 허용값이 아님 ({', '.join(k.value for k in NodeKind)})")
        if map_data.get("kind") == MapKind.PROCESS.value and not (
                isinstance(node.get("col"), int) and node["col"] >= 0):
            report.error("E-NODE-FIELD", f"요소 {node_id}: 업무 프로세스 도식의 요소에는 단계 순서 col (0 이상의 정수) 이 필요함")
        col = node.get("col")
        if map_data.get("kind") == MapKind.ARCHITECTURE.value and col is not None and (
                isinstance(col, bool) or not isinstance(col, (int, float))):
            # 좌우 순서는 값의 크기로 정하므로 숫자와 문자열이 섞이면 순서를 비교할 수 없다.
            report.error("E-NODE-FIELD", f"요소 {node_id}: 아키텍처 도식의 col 은 숫자여야 함 (같은 계층 안의 좌우 순서)")
        if node.get("group") not in group_ids:
            report.error("E-NODE-GROUP", f"요소 {node_id}: group '{node.get('group')}' 가 groups 에 없음")
    for node in nodes:
        parent = node.get("parent")
        if parent is not None and parent not in seen:
            report.error("E-NODE-PARENT", f"요소 {node.get('id')}: parent '{parent}' 가 nodes 에 없음")
    if len(report.errors) == before:
        _check_tree(nodes, report)
    for index, edge in enumerate(map_data.get("edges") or []):
        for end in ("from", "to"):
            if edge.get(end) not in seen:
                report.error("E-EDGE-END", f"관계 {index + 1}: {end} '{edge.get(end)}' 가 nodes 에 없음")
        if edge.get("from") == edge.get("to"):
            report.error("E-EDGE-END", f"관계 {index + 1}: from 과 to 가 같음")
    return len(report.errors) == before


def _check_tree(nodes: List[dict], report: Report) -> None:
    by_id = {n["id"]: n for n in nodes}
    tree = children_of(nodes)
    for node in nodes:
        trail, current = set(), node
        while current.get("parent") is not None:
            if current["id"] in trail:
                report.error("E-NODE-PARENT", f"요소 {node['id']}: parent 관계가 순환함")
                break
            trail.add(current["id"])
            current = by_id[current["parent"]]
        leaf = is_leaf(node, tree)
        has_anchor = bool(node.get("anchors"))
        if not leaf and has_anchor:
            report.error("E-NODE-ANCHOR", f"요소 {node['id']}: 하위 요소가 있는 요소는 anchors 를 두지 않음 (코드 위치는 하위 요소가 가짐)")
        if not leaf and not str(node.get("headline") or "").strip():
            report.error("E-NODE-FIELD", f"요소 {node['id']}: 상세 도식의 headline 이 비어 있음")
        if leaf and not has_anchor and node.get("kind") != NodeKind.EXTERNAL.value:
            report.error("E-NODE-ANCHOR", f"요소 {node['id']}: anchors 가 비어 있음 (범위 밖 주체는 kind 를 external 로 지정)")


# ---------------------------------------------------------------- 위치 해석

TIER_RANGE, TIER_FILE, TIER_GLOB = 0, 1, 2


class LineOwners:
    """대상 줄마다 귀속된 요소나 제외 항목을 기록한다.

    줄 범위 위치가 파일 전체 위치보다, 파일 전체 위치가 glob 위치보다 우선한다.
    넓은 위치는 더 좁은 위치가 차지하지 않은 줄만 차지하므로 "이 파일에서 시험 코드를 뺀 나머지"
    같은 귀속을 줄 범위의 나열 없이 표현할 수 있다. 같은 종류의 위치끼리는 한쪽이 다른 쪽 안에
    완전히 들어 있을 때 안쪽 위치가 우선하므로 클래스와 그 안의 메서드를 서로 다른 곳에 줄 수 있다.
    """

    def __init__(self, scope_files: ScopeFiles) -> None:
        self.files = scope_files.files
        self.owner: Dict[str, Dict[int, str]] = {path: {} for path in self.files}
        self.tier: Dict[str, Dict[int, int]] = {path: {} for path in self.files}
        self.span: Dict[str, Dict[int, Tuple[int, int]]] = {path: {} for path in self.files}
        self.group: Dict[str, Dict[int, frozenset]] = {path: {} for path in self.files}

    def claim(self, owner: str, path: str, start: int, end: int, tier: int,
              group: frozenset = frozenset()) -> Tuple[int, List[Tuple[int, str]]]:
        """구간을 귀속시킨다. 새로 차지한 줄 수와 겹침 오류가 되는 줄을 돌려준다.

        이미 귀속된 줄은 그대로 둔다. 같은 단계의 다른 소유자가 가진 줄은 그 소유자의 구간이
        이번 구간 안에 완전히 들어 있을 때만 정상이고 그 밖에는 겹침 오류가 된다.
        glob 위치는 파일마다 파일 전체를 차지하므로 group(그 glob 에 해당하는 파일 집합)의
        포함 관계로 안팎을 가린다.
        """
        source, clashes, claimed = self.files[path], [], 0
        for line_no in range(start, end + 1):
            if not source.is_target(line_no):
                continue
            current = self.owner[path].get(line_no)
            if current is None:
                self.owner[path][line_no] = owner
                self.tier[path][line_no] = tier
                self.span[path][line_no] = (start, end)
                self.group[path][line_no] = group
                claimed += 1
            elif current != owner and self.tier[path][line_no] == tier:
                inner_start, inner_end = self.span[path][line_no]
                if group:
                    nested = self.group[path][line_no] < group
                else:
                    nested = start <= inner_start and inner_end <= end and (inner_start, inner_end) != (start, end)
                if not nested:
                    clashes.append((line_no, current))
        return claimed, clashes

    def unassigned(self, path: str) -> List[int]:
        owned = self.owner[path]
        return [n for n in self.files[path].target_line_numbers() if n not in owned]

    def count_prefix(self, prefix: str) -> int:
        return sum(1 for owned in self.owner.values() for o in owned.values() if o.startswith(prefix))

    def count_owner(self, owner: str) -> int:
        return sum(1 for owned in self.owner.values() for o in owned.values() if o == owner)

    def has_prefix(self, path: str, prefix: str) -> bool:
        return any(o.startswith(prefix) for o in self.owner[path].values())


def _lines_of(entry: dict, source: SourceFile, where: str, report: Report) -> Optional[Tuple[int, int]]:
    lines = entry.get("lines")
    if lines is None:
        return (1, max(len(source.lines), 1))
    if (not isinstance(lines, list) or len(lines) != 2
            or not all(isinstance(v, int) for v in lines)):
        report.error("E-LINES", f"{where}: lines 는 [시작 줄, 끝 줄] 정수 두 개여야 함")
        return None
    start, end = lines
    if not 1 <= start <= end <= len(source.lines):
        report.error("E-LINES", f"{where}: {source.path} 는 {len(source.lines)}줄인데 lines 가 [{start}, {end}]")
        return None
    return (start, end)


def _token_present(token: str, source: SourceFile, start: int, end: int) -> bool:
    return token in source.text_of(start, end)


def _resolve_symbol(symbol: str, source: SourceFile) -> Optional[Tuple[int, int]]:
    """lines 없이 symbol 만 적은 위치를 정의 목록에서 찾는다 (Python 파일)."""
    if source.language != "Python":
        return None
    matches = [d for d in python_definitions(source) if d["name"] == symbol]
    return (matches[0]["start"], matches[0]["end"]) if len(matches) == 1 else None


def resolve_anchor(anchor: dict, scope_files: ScopeFiles, where: str,
                   report: Report) -> List[ResolvedAnchor]:
    if "glob" in anchor:
        pattern = glob_to_regex(str(anchor["glob"]))
        paths = [p for p in sorted(scope_files.files) if pattern.match(p)]
        if not paths:
            report.error("E-ANCHOR-FILE", f"{where}: glob '{anchor['glob']}' 에 해당하는 범위 내 파일이 없음")
        return [ResolvedAnchor(p, 1, max(len(scope_files.files[p].lines), 1), whole_file=True,
                               tier=TIER_GLOB, source=str(anchor["glob"])) for p in paths]
    path = str(anchor.get("file") or "")
    source = scope_files.files.get(path)
    if source is None:
        reason = next((item["reason"] for item in scope_files.skipped if item["path"] == path), "")
        detail = f"읽지 않은 파일: {reason}" if reason else "scope 의 include 와 exclude, 경로 표기를 확인"
        report.error("E-ANCHOR-FILE", f"{where}: '{path}' 는 범위 내 파일이 아님 ({detail})")
        return []
    symbol = anchor.get("symbol")
    if anchor.get("lines") is None and symbol:
        span = _resolve_symbol(str(symbol), source)
        if span is None:
            # Python 밖의 파일은 원인이 정의 이름이 아닌 형태 선택이므로 고칠 형태를 바로 알린다.
            if source.language != "Python":
                report.error("E-ANCHOR-SYMBOL", f"{where}: {path} 는 Python 파일로 판별되지 않아 symbol 만 적는 형태를 쓸 수 없음 "
                             "(줄 범위 위치는 lines 와 symbol 을 함께 기재하고 파일 전체 위치는 symbol 을 빼고 기재). 이 위치의 줄은 귀속되지 않아 미귀속과 규칙 근거 오류가 함께 나올 수 있음")
                return []
            report.error("E-ANCHOR-SYMBOL", f"{where}: {path} 에서 정의 '{symbol}' 를 하나로 찾지 못함 (정의 이름만 적는 형태는 Python 파일에 사용. 그 밖의 언어와 이름이 중복된 정의는 lines 를 함께 기재. "
                                              "Python 파일이면 inventory 의 정의 이름과 같게 표기)"
                         + (f". {source.cache['python_parse_error']}. lines 와 symbol 을 함께 기재하거나 더 새로운 Python 으로 실행"
                            if source.cache.get("python_parse_error") else ""))
            return []
        return [ResolvedAnchor(path, span[0], span[1], str(symbol))]
    span = _lines_of(anchor, source, where, report)
    if span is None:
        return []
    if symbol and not _token_present(str(symbol), source, *span):
        first, last = max(1, span[0] - NEARBY_LINES), min(len(source.lines), span[1] + NEARBY_LINES)
        near = [n for n in range(first, last + 1) if _token_present(str(symbol), source, n, n)]
        note = (f"이 식별자는 {', '.join(str(n) for n in near[:3])}줄에 있으므로 줄 범위를 넓히거나 범위 안의 식별자로 교체" if near
                else "줄 범위나 식별자를 원본과 다시 대조")
        report.error("E-ANCHOR-TOKEN", f"{where}: {path} {span[0]}-{span[1]}줄에 '{symbol}' 가 없음 ({note}). "
                     "이 위치의 줄은 귀속되지 않아 미귀속과 규칙 근거 오류가 함께 나올 수 있음")
        return []
    whole = anchor.get("lines") is None
    return [ResolvedAnchor(path, span[0], span[1], str(symbol) if symbol else None,
                           whole_file=whole, tier=TIER_FILE if whole else TIER_RANGE)]


def _python_rest_names(source: SourceFile, is_rest) -> List[Tuple[str, str]]:
    """나머지에 통째로 들어 있는 함수 정의의 (표기 이름, 검색 이름) 목록."""
    return [(str(d["name"]), str(d["name"]).split(".")[-1]) for d in python_definitions(source)
            if d["kind"] != "class"
            and all(is_rest(n) for n in range(d["start"], d["end"] + 1) if source.is_target(n))]


def _brace_rest_names(source: SourceFile, is_rest) -> List[Tuple[str, str]]:
    """Python 밖의 언어에서 나머지에 있는 함수 정의와 함수형 매크로의 이름을 어림으로 찾는다."""
    names = []
    for n in range(1, len(source.lines) + 1):
        if source.is_target(n) and is_rest(n):
            name = definition_name_at(source, n)
            if name:
                names.append((name, name))
    return names


def _referenced_rest_definitions(source: SourceFile, owner: str, owners: LineOwners) -> str:
    """나머지로 제외된 정의 가운데 요소에 귀속된 코드가 이름을 언급하는 정의를 알린다.

    제외 사유만으로는 드러나지 않는 누락을 찾는 단서이다. 이름이 같은 다른 정의도 포함될 수 있다.
    Python 은 정의 목록을, 그 밖의 언어는 줄의 모양으로 어림한 정의 이름을 사용한다.
    """
    owned = owners.owner[source.path]

    def is_rest(line_no: int) -> bool:
        return owned.get(line_no) == owner

    python = source.language == "Python"
    rest = _python_rest_names(source, is_rest) if python else _brace_rest_names(source, is_rest)
    if not rest:
        return ""
    node_text = "\n".join(
        other.lines[n - 1] for path, other in owners.files.items()
        for n, who in sorted(owners.owner[path].items()) if who.startswith("node:"))
    names: List[str] = []
    for shown, short in rest:
        if short.startswith("__") or len(short) < MIN_REFERENCE_NAME_CHARS or shown in names:
            continue
        if python:
            # 속성 접근(.이름)이나 직접 호출(이름 괄호)만 언급으로 본다. 같은 낱말의 변수는 제외한다.
            used = rf"\.{re.escape(short)}(?![A-Za-z0-9_])|(?<![A-Za-z0-9_.]){re.escape(short)}\s*\("
        else:
            # 함수 포인터 대입과 콜백 등록도 언급이므로 이름이 낱말로 나오면 언급으로 본다.
            used = rf"(?<![A-Za-z0-9_-]){re.escape(short)}(?![A-Za-z0-9_-])"
        if re.search(used, node_text):
            names.append(shown)
    if not names:
        return ""
    # 화면 출력은 길이에서 잘리고 --json 출력에는 전체가 실린다.
    return f". 도식에 반영한 코드가 이름을 언급하는 나머지 정의: {', '.join(names)} (이름만 같은 다른 정의일 수 있음)"


def assign_lines(map_data: dict, scope_files: ScopeFiles, owners: LineOwners, report: Report) -> None:
    """요소의 코드 위치와 제외 목록을 좁은 위치부터 차례로 귀속시킨다."""
    tree = children_of(map_data["nodes"])
    claims = []      # (단계, 소유자, 위치 설명, 해석한 위치, 제외 기록, glob 의 파일 집합)

    def glob_group(items: List[ResolvedAnchor]) -> frozenset:
        return frozenset(i.file for i in items) if items and items[0].tier == TIER_GLOB else frozenset()

    for node in map_data["nodes"]:
        if not is_leaf(node, tree):
            continue
        resolved: List[ResolvedAnchor] = []
        for index, anchor in enumerate(node.get("anchors") or []):
            where = f"요소 {node['id']} 위치 {index + 1}"
            items = resolve_anchor(anchor, scope_files, where, report)
            if not items:
                path = anchor.get("file")
                report.unresolved_nodes.setdefault(node["id"], set()).add(
                    path if path in scope_files.files else ANY_FILE)
            for item in items:
                resolved.append(item)
                claims.append((item.tier, f"node:{node['id']}", where, item, None, glob_group(items)))
        report.node_anchors[node["id"]] = resolved
    for index, entry in enumerate(map_data.get("exclusions") or []):
        where = f"제외 {index + 1}"
        reason = str(entry.get("reason") or "").strip()
        if not reason:
            report.error("E-EXCLUSION", f"{where}: reason 이 비어 있음")
            continue
        items = resolve_anchor(entry, scope_files, where, report)
        for item in items:
            record = {"reason": reason, "file": item.file, "start": item.start, "end": item.end,
                      "whole_file": item.whole_file, "source": item.source, "lines": 0}
            report.exclusions.append(record)
            claims.append((item.tier, f"excl:{reason}", where, item, record, glob_group(items)))
    narrow_first = sorted(claims, key=lambda claim: (claim[0], len(claim[5]) or claim[3].end - claim[3].start))
    rest_exclusions = []   # 파일의 나머지를 차지한 제외 항목. 모든 귀속이 끝난 뒤에 참고로 알린다.
    for tier, owner, where, item, record, group in narrow_first:
        claimed, clashes = owners.claim(owner, item.file, item.start, item.end, tier, group)
        if clashes:
            line_no, other = clashes[0]
            kind, name = other.split(":", 1)
            other_text = f"요소 {name}" if kind == "node" else f"제외 항목(사유 '{name}')"
            report.error("E-OVERLAP", f"{where}: {item.file} {line_no}줄 등 {len(clashes)}줄이 {other_text} 에도 속함 "
                                      "(한 줄은 한 곳에만 귀속. 좁은 위치가 넓은 위치보다 우선하며 같은 종류의 위치는 "
                                      "한쪽이 다른 쪽 안에 완전히 들어 있을 때만 안쪽이 우선함. 일부만 겹치거나 범위가 같으면 오류)")
        # 좁은 위치가 먼저 가져간 줄은 이 위치에 귀속되지 않는다. 대응표가 그 차이를 알리도록 두 값을 함께 남긴다.
        target = scope_files.files[item.file].is_target
        item.claimed, item.span_lines = claimed, sum(1 for n in range(item.start, item.end + 1) if target(n))
        if record is not None:
            record["lines"], record["span_lines"] = claimed, item.span_lines
            if tier != TIER_RANGE and claimed and owners.has_prefix(item.file, "node:"):
                rest_exclusions.append((where, owner, item, record))
    for where, owner, item, record in rest_exclusions:
        report.hint(REST_HINT_CODE, f"{where}: {item.file} 에서 요소에 귀속되지 않은 나머지 {record['lines']}줄을 '{record['reason']}' 사유로 제외함. "
                              "도식의 목적과 관련된 정의나 설정이 나머지에 없는지 정의 목록이나 파일의 내용으로 확인"
                              + _referenced_rest_definitions(scope_files.files[item.file], owner, owners))
    for node_id in report.node_anchors:
        report.node_lines[node_id] = owners.count_owner(f"node:{node_id}")


def check_coverage(scope_files: ScopeFiles, owners: LineOwners, report: Report) -> int:
    total_unassigned = 0
    for path in sorted(scope_files.files):
        missing = owners.unassigned(path)
        total_unassigned += len(missing)
        source = scope_files.files[path]
        for start, end in _merge_over_blank(missing, source):
            preview = source.lines[start - 1].strip()[:PREVIEW_CHARS]
            report.error("E-UNASSIGNED", f"{path} {start}-{end}줄이 미귀속: {preview}")
    return total_unassigned


def _merge_over_blank(line_numbers: List[int], source: SourceFile) -> List[Tuple[int, int]]:
    """사이에 공백 줄만 있는 미귀속 구간을 하나로 합쳐 목록을 줄인다."""
    merged: List[Tuple[int, int]] = []
    for start, end in merge_ranges(line_numbers):
        if merged and not any(source.is_target(n) for n in range(merged[-1][1] + 1, start)):
            merged[-1] = (merged[-1][0], end)
        else:
            merged.append((start, end))
    return merged


# ---------------------------------------------------------------- 근거 점검


def _check_evidence(entry: dict, scope_files: ScopeFiles, where: str,
                    report: Report) -> Optional[ResolvedAnchor]:
    """관계와 업무 규칙의 근거 위치를 확인한다. 식별자가 그 줄에 있어야 한다."""
    path = str(entry.get("file") or "")
    source = scope_files.files.get(path)
    token = str(entry.get("token") or "")
    if source is None or not token or entry.get("lines") is None:
        report.error("E-EVIDENCE", f"{where}: 근거에는 범위 내 file, lines, token 이 모두 필요함")
        return None
    span = _lines_of(entry, source, where, report)
    if span is None:
        return None
    if not _token_present(token, source, *span):
        # 줄 번호가 한두 줄 어긋난 경우와 식별자 표기가 틀린 경우를 구분하도록 앞뒤 줄을 함께 살핀다.
        first, last = max(1, span[0] - NEARBY_LINES), min(len(source.lines), span[1] + NEARBY_LINES)
        near = [n for n in range(first, last + 1) if _token_present(token, source, n, n)]
        note = (f" (이 식별자는 {', '.join(str(n) for n in near[:3])}줄에 있음)" if near
                else f" (앞뒤 {NEARBY_LINES}줄에도 없으므로 식별자의 표기와 file 지정을 확인)")
        report.error("E-EVIDENCE", f"{where}: {path} {span[0]}-{span[1]}줄에 '{token}' 가 없음{note}")
        return None
    return ResolvedAnchor(path, span[0], span[1], token)


def check_edges(map_data: dict, scope_files: ScopeFiles, report: Report) -> None:
    for index, edge in enumerate(map_data.get("edges") or []):
        where = f"관계 {index + 1} ({edge.get('from')} → {edge.get('to')})"
        evidence = edge.get("evidence")
        if not isinstance(evidence, dict):
            report.error("E-EVIDENCE", f"{where}: evidence 가 없음 (호출, 가져오기, 자료 읽기와 쓰기 등 관계가 드러나는 줄을 지정)")
            continue
        _check_evidence(evidence, scope_files, where, report)


def check_facts(map_data: dict, scope_files: ScopeFiles, owners: LineOwners,
                report: Report) -> None:
    for node in map_data["nodes"]:
        for index, fact in enumerate(node.get("facts") or []):
            where = f"요소 {node['id']} 업무 규칙 {index + 1}"
            if not str(fact.get("text") or "").strip():
                report.error("E-FACT", f"{where}: text 가 비어 있음")
                continue
            found = _check_evidence(fact, scope_files, where, report)
            if found is None:
                continue
            outside = [n for n in range(found.start, found.end + 1)
                       if scope_files.files[found.file].is_target(n)
                       and owners.owner[found.file].get(n) != f"node:{node['id']}"]
            if outside:
                # 좁은 위치가 넓은 위치보다 우선하므로 그 줄을 가져간 쪽을 함께 알린다.
                holder = owners.owner[found.file].get(outside[0], "")
                kind, _, name = holder.partition(":")
                taken = (f" ({outside[0]}줄은 요소 {name} 에 귀속됨)" if kind == "node"
                         else f" ({outside[0]}줄은 제외 항목에 해당)" if holder else f" ({outside[0]}줄은 어느 요소에도 귀속되지 않음)")
                # 요소의 위치가 해석되지 않으면 그 줄이 어디에도 귀속되지 않아 이 오류가 따라 나온다. 원인을 함께 알린다.
                failed_files = report.unresolved_nodes.get(node["id"], set())
                cause = (" (이 요소의 코드 위치 오류를 먼저 해결)"
                         if found.file in failed_files or ANY_FILE in failed_files else "")
                report.error("E-FACT", f"{where}: 근거 {found.file} {found.start}-{found.end}줄이 이 요소의 코드 위치 밖에 있음{taken}{cause}")


def _subtree(node_id: object, tree: Dict[Optional[str], List[dict]]) -> Set[object]:
    """요소와 그 아래의 모든 하위 요소의 id 를 돌려준다. 이미 본 요소는 다시 보지 않아 parent 가 순환해도 끝난다."""
    found: Set[object] = set()
    pending = [node_id]
    while pending:
        current = pending.pop()
        if current not in found:
            found.add(current)
            pending.extend(child.get("id") for child in tree.get(current, []))
    return found


def _evidence_line(evidence: object, scope_files: ScopeFiles) -> Optional[Tuple[str, int]]:
    """관계 근거의 대표 줄을 돌려준다. 근거 범위에서 token 이 처음 나오는 줄이다.

    근거는 관계가 드러나는 줄 하나와 그 줄의 token 으로 적는다. 범위 전체를 근거로 보면 넓은 범위 안에서
    다른 요소가 하는 실제 호출까지 근거로 처리된다. 형식이 어긋난 근거는 관계 점검이 오류로 알리므로 None 을 돌려준다.
    """
    if not isinstance(evidence, dict):
        return None
    source = scope_files.files.get(str(evidence.get("file")))
    lines, token = evidence.get("lines"), str(evidence.get("token") or "")
    if source is None or not token or not (
            isinstance(lines, list) and len(lines) == 2 and all(isinstance(n, int) for n in lines)):
        return None
    for line_no in range(max(lines[0], 1), min(lines[1], len(source.lines)) + 1):
        if token in source.lines[line_no - 1]:
            return source.path, line_no
    return None


def hint_edge_candidates(map_data: dict, scope_files: ScopeFiles, owners: LineOwners, report: Report) -> None:
    """한 요소의 코드가 다른 요소의 식별자를 언급하는데 관계가 없는 쌍을 알린다.

    이름이 같은 다른 식별자도 걸리므로 오류가 아닌 참고로 보고한다.
    """
    parent_of = {n.get("id"): n.get("parent") for n in map_data.get("nodes") or [] if isinstance(n, dict)}

    def lineage(node_id: object) -> List[object]:
        chain, seen = [], set()
        while node_id is not None and node_id not in seen:
            seen.add(node_id)
            chain.append(node_id)
            node_id = parent_of.get(node_id)
        return chain

    # 상위 요소 사이의 관계는 그 하위 요소 쌍의 관계를 대신 적은 것이므로 하위 쌍을 다시 후보로 알리지 않는다.
    linked = {frozenset((a, b)) for e in map_data.get("edges") or [] if isinstance(e, dict)
              for a in [e.get("from")] for b in [e.get("to")]}
    declared = [(e.get("from"), e.get("to")) for e in map_data.get("edges") or [] if isinstance(e, dict)]

    def covered(one: object, other: object) -> bool:
        """두 요소 또는 그 상위 요소 사이에 관계가 이미 있는지 판정한다."""
        mine, theirs = lineage(one), lineage(other)
        return any((src in mine and dst in theirs) or (src in theirs and dst in mine) for src, dst in declared)

    # 다른 관계의 근거 줄에서 그 관계의 요소나 그 하위 요소의 이름을 언급한 것은 이미 지도에 반영된 언급이다(등록표의 등록 줄 등).
    # 후보의 대상은 하위 요소가 없는 요소이므로 상위 요소 사이 관계의 근거 줄은 그 하위 요소에 이어 준다.
    tree = children_of([n for n in map_data.get("nodes") or [] if isinstance(n, dict)])
    evidence_lines: Dict[object, Set[Tuple[str, int]]] = {}
    for edge in map_data.get("edges") or []:
        line = _evidence_line(edge.get("evidence") if isinstance(edge, dict) else None, scope_files)
        if line is not None:
            for node_id in _subtree(edge.get("from"), tree) | _subtree(edge.get("to"), tree):
                evidence_lines.setdefault(node_id, set()).add(line)

    # 파일 전체 위치의 요소도 실제로 차지한 줄만 본다. 다른 요소가 가져간 줄은 그 요소의 코드이다.
    positions: Dict[str, List[Tuple[str, int, str]]] = {node_id: [] for node_id in report.node_anchors}
    for path, line_owners in owners.owner.items():
        for line_no in sorted(line_owners):
            kind, _, name = line_owners[line_no].partition(":")
            if kind == "node" and name in positions:
                source = scope_files.files[path]
                positions[name].append((path, line_no, code_only(source, source.lines[line_no - 1])))
    texts = {node_id: "\n".join(code for _path, _line_no, code in found) for node_id, found in positions.items()}
    name_targets: Dict[str, List[str]] = {}
    for target_id, anchors in report.node_anchors.items():
        # 'fn run', 'Product.allocate' 같은 표기에서 마지막 식별자만 사용한다.
        # 자연어 문서의 식별자는 일반 낱말이어서 다른 요소의 문장에 흔히 나오므로 후보에 쓰지 않는다.
        # 낱말이 셋 이상인 식별자는 코드 조각이어서 마지막 낱말이 그 요소의 이름이 아니다.
        names = {re.split(r"[\s.:]+", a.symbol.strip())[-1] for a in anchors if a.symbol and not a.whole_file
                 and len(a.symbol.split()) <= 2
                 and Path(untagged_name(a.file)).suffix.lower() not in PROSE_SUFFIXES}
        for name in names:
            # 기호만 적은 symbol 과 'so', 'no' 처럼 낱말 조각으로 남은 짧은 이름은 제외한다.
            # 예약어와 흔한 낱말은 어느 코드에나 나오므로 요소를 가리키는 이름으로 쓰지 않는다.
            # __init__ 같은 언어 규약 이름은 모든 클래스에 있어 호출 관계의 단서가 되지 않는다.
            if (re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name) and len(name) >= MIN_REFERENCE_NAME_CHARS
                    and name.lower() not in CANDIDATE_STOP_NAMES and not name.startswith("__")):
                name_targets.setdefault(name, []).append(target_id)
    if not name_targets and len(report.node_anchors) > 1:
        report.hint(EDGE_HINT_CODE, "관계 후보를 산출할 식별자가 없음 (줄 범위 위치에 그 줄의 식별자를 symbol 로 적으면 산출됨)")
    for name in sorted(name_targets):
        targets = name_targets[name]
        pattern = re.compile(r"(?<![A-Za-z0-9_])" + re.escape(name) + r"(?![A-Za-z0-9_])")
        for target_id in targets:
            sources, first_mentions = [], []
            for source_id, text in texts.items():
                pair = frozenset((source_id, target_id))
                # 같은 이름을 가진 요소의 언급은 자기 정의를 가리키는 경우가 많아 후보에서 뺀다.
                if source_id in targets or pair in linked or covered(source_id, target_id) or not pattern.search(text):
                    continue
                mention = next(((path, line_no) for path, line_no, code in positions[source_id] if pattern.search(code)
                                and (path, line_no) not in evidence_lines.get(target_id, ())), None)
                if mention:
                    linked.add(pair)
                    sources.append(source_id)
                    first_mentions.append(f"{source_id} {mention[0]} {mention[1]}줄")
            if not sources:
                continue
            # 같은 이름을 여러 요소가 쓰면 이름만으로 대상을 정할 수 없으므로 그 사실을 함께 알린다.
            shared = [other for other in targets if other != target_id]
            note = f" (같은 이름이 요소 {', '.join(shared)} 에도 있어 가리키는 대상을 코드로 확인)" if shared else ""
            # 언급이 호출인지 주소나 메시지 문자열 속 낱말인지는 언어마다 표기가 달라 그 줄을 읽고 판단하도록 위치를 알린다.
            note += f" (언급한 줄: {'; '.join(first_mentions)})"
            report.hint(EDGE_HINT_CODE,
                        f"요소 {', '.join(sources)} 의 코드가 요소 {target_id} 의 '{name}' 를 언급하나 관계가 없음{note}")
    _hint_excluded_entry_files(name_targets, scope_files, owners, report)


def _hint_excluded_entry_files(name_targets: Dict[str, List[str]], scope_files: ScopeFiles, owners: LineOwners,
                               report: Report) -> None:
    """파일 전체를 제외한 코드 파일이 요소의 식별자를 부르면 알린다.

    요소의 줄이 없는 파일은 범위 참고에 나오지 않는다. 그 파일이 요청한 절차를 시작하는 진입점(구독, 예약 실행 등)이면
    제외 사유가 맞는지 다시 볼 수 있도록 참고로 알린다. 가져오기 선언은 호출이 아니므로 이름 뒤에 괄호가 오는 줄만 본다.
    """
    for path in sorted(owners.owner):
        source = scope_files.files[path]
        line_owners = owners.owner[path]
        # 헤더 파일의 함수 원형은 호출처럼 보이나 선언이므로 진입점 판단에서 뺀다.
        if not line_owners or Path(untagged_name(path)).suffix.lower() in PROSE_SUFFIXES | HEADER_SUFFIXES:
            continue
        if not all(owner.startswith("excl:") for owner in line_owners.values()):
            continue
        text = "\n".join(code_only(source, line) for line in source.lines)
        called = [name for name in sorted(name_targets)
                  if re.search(r"(?<![A-Za-z0-9_])" + re.escape(name) + r"\s*\(", text)]
        if called:
            targets = sorted({target for name in called for target in name_targets[name]})
            shown = ", ".join(f"'{name}'" for name in called[:3]) + (" 등" if len(called) > 3 else "")
            report.hint(EDGE_HINT_CODE, f"파일 전체를 제외한 {path} 의 코드가 요소 {', '.join(targets[:5])} 의 {shown} 를 부름 "
                                        "(요청한 절차가 이 파일에서 시작되면 요소로 반영)")


CANDIDATE_STOP_NAMES = frozenset(
    "class struct interface enum function def func return true false null none nil self this new import export "
    "const let var public private protected static final void main index name type value data item list get set "
    "init create update delete add remove run start stop open close read write call handle process "
    "error failed success result status config options args params "
    "else elif for while switch case try catch except finally with async await yield break continue default "
    "endif ifdef ifndef define undef include".split())   # 뒤의 여섯 낱말은 전처리와 조립 지시문
PROSE_SUFFIXES = frozenset({".md", ".markdown", ".txt", ".rst", ".adoc"})
HEADER_SUFFIXES = frozenset({".h", ".hh", ".hpp", ".hxx"})
PREPROCESSOR_LANGUAGES = frozenset({"C", "C++", "C/C++ 헤더", "Objective-C", "Pro*C", "C#", "Swift", "Assembly"})
DIRECTIVE = re.compile(r"\s*#\s*(ifdef|ifndef|if|elif|elseif|else|endif)\b(.*)")
# 어셈블러의 조건부 조립 지시문. 도구마다 표기가 달라 줄 맨 앞의 if 계열 낱말을 본다 (#if, .ifeq, %ifidni, if, IFDEF 등).
# 기호와 낱말 사이를 띄운 줄은 '#' 로 시작하는 주석일 수 있어 지시문으로 보지 않는다.
ASSEMBLY_DIRECTIVE = re.compile(r"^\s*([#.%]?)(if[a-z0-9]*|else|elif|elseif|elsif|endif|endc|eif)\b(.*)$", re.IGNORECASE)
# 기호(#, ., %)가 붙은 if 계열 낱말은 모두 조건을 여는 지시문이다. 기호 없이 적는 방언은 같은 모양의 레이블과
# 구별되지 않으므로 지시문으로 알려진 낱말만 본다.
BARE_ASSEMBLY_CONDITIONALS = frozenset("ifdef ifndef ifconst ifnconst ifidn ifdif ifnb ifb ife if".split())
ASSEMBLY_BLOCK_ENDS = frozenset({"endif", "endc", "eif"})
LEADING_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
# 괄호 앞뒤의 공백은 한 번씩만 받는다 (공백이 긴 줄에서 시간이 줄 길이의 제곱으로 늘지 않게 함).
NOT_DEFINED_CONDITION = re.compile(r"!\s*defined\s*(?:\(\s*)?([A-Za-z_][A-Za-z0-9_]*)\s*\)?")
OPENING_DIRECTIVES = ("if", "ifdef", "ifndef")


ASSEMBLY_BLOCK_TURNS = frozenset("else elif elseif elsif".split())   # 분기를 바꾸는 지시문


def _conditional_directive(source: SourceFile, line: str) -> Optional[Tuple[str, str, str]]:
    """조건부 구간을 여닫는 지시문이면 (종류, 조건, 표기) 를 돌려준다. 종류는 if, ifdef, ifndef, endif 등이다."""
    if source.language == "Assembly":
        found = ASSEMBLY_DIRECTIVE.match(line)
        if not found:
            return None
        word = found.group(2).lower()
        if word in ASSEMBLY_BLOCK_ENDS:
            kind = "endif"
        elif word in ASSEMBLY_BLOCK_TURNS:
            kind = "else"
        elif found.group(1) or word in BARE_ASSEMBLY_CONDITIONALS:
            kind = "ifndef" if word == "ifndef" else "if"
        else:
            return None
        return kind, found.group(3).split(";")[0], found.group(1) + found.group(2)
    found = DIRECTIVE.match(line)
    return (found.group(1), found.group(2), "#" + found.group(1)) if found else None


def _is_redefinition_guard(kind: str, condition: str, following: str) -> bool:
    """'#ifndef X' 나 '#if !defined(X)' 바로 뒤에 '#define X' 가 오면 중복 정의 방지 선언이다.

    '#ifndef X' 뒤에 주석이 붙은 줄도 같은 선언이므로 조건의 첫 이름만 본다.
    """
    if kind == "ifndef":
        named = LEADING_NAME.match(condition)
        name = named.group(0) if named else ""
    else:
        named = NOT_DEFINED_CONDITION.fullmatch(condition)
        name = named.group(1) if named else ""
    return bool(name) and re.match(rf"\s*#\s*define\s+{re.escape(name)}\b", following) is not None


def _close_branch(block: dict, end: int) -> None:
    """조건부 구간의 분기 하나를 닫는다. 요소의 줄이 있는 분기만 남긴다."""
    if block["nodes"]:
        block["parts"].append((block["start"], end, ", ".join(sorted(block["nodes"]))))
        block["nodes"] = set()


def hint_conditional_blocks(map_data: dict, scope_files: ScopeFiles, owners: LineOwners, report: Report) -> None:
    """요소에 귀속된 줄이 전처리기의 조건부 컴파일 구간 안에 있으면 조건별로 알린다.

    어느 분기가 빌드되는지는 빌드 구성에 달려 있어 코드만으로 정할 수 없으므로 참고로 보고한다.
    헤더 중복 포함 방지 선언과 C++ 연결 선언은 업무와 무관하여 알리지 않는다.
    """
    # 처리 방식을 정한 조건은 지도의 scope.reviewed_conditions 에 적어 두면 다시 알리지 않는다.
    reviewed = [str(text) for text in (map_data.get("scope") or {}).get("reviewed_conditions") or [] if str(text).strip()]
    places: Dict[str, List[str]] = {}
    for path in sorted(scope_files.files):
        source = scope_files.files[path]
        if source.language not in PREPROCESSOR_LANGUAGES:
            continue
        owned = owners.owner[path]
        stack: List[dict] = []
        for line_no, line in enumerate(source.lines, 1):
            directive = _conditional_directive(source, line)
            if directive is None:
                owner_kind, _, name = owned.get(line_no, "").partition(":")
                if source.is_target(line_no) and owner_kind == "node":
                    for block in stack:
                        block["nodes"].add(name)
                continue
            kind, condition_text, shown = directive
            condition_text = condition_text.strip()
            if kind in OPENING_DIRECTIVES:
                condition = f"{shown} {condition_text}".strip()
                following = next((text for text in source.lines[line_no:] if text.strip()), "")
                guard = _is_redefinition_guard(kind, condition_text, following)
                stack.append({"start": line_no, "condition": condition, "nodes": set(), "parts": [],
                              "skip": guard or "__cplusplus" in condition})
            elif kind.startswith("el") and stack:
                # else 계열 지시문은 분기를 바꾼다. 요소의 줄이 어느 분기에 있는지 보이도록 구간을 분기별로 나눈다.
                _close_branch(stack[-1], line_no - 1)
                stack[-1]["start"] = line_no
            elif kind == "endif" and stack:
                block = stack.pop()
                _close_branch(block, line_no)
                if block["parts"] and not block["skip"]:
                    places.setdefault(block["condition"], []).extend(
                        f"{path} {start}-{end}줄(요소 {nodes})" for start, end, nodes in block["parts"])
    skipped = [condition for condition in places if any(text in condition for text in reviewed)]
    if skipped:
        report.hint(CONDITIONAL_HINT_CODE, f"scope.reviewed_conditions 에 해당하여 알리지 않은 조건부 컴파일 구간의 조건 {len(skipped)}종")
    for condition, found_places in places.items():
        if condition in skipped:
            continue
        report.hint(CONDITIONAL_HINT_CODE,
                    f"조건부 컴파일 구간 '{condition}' 안에 요소의 줄이 있음 "
                    f"(references/c-family.md 의 분기 종류에 따라 처리): {', '.join(found_places)}")


def hint_stage_names(map_data: dict, report: Report) -> None:
    """업무 프로세스 도식에서 단계 이름의 수와 단계 열의 수가 다르면 알린다. 남는 열은 이름 없이 그려진다."""
    if map_data.get("kind") != MapKind.PROCESS.value:
        return
    pages = [(None, map_data.get("stages"), "개요 쪽")]
    pages += [(n["id"], n.get("stages"), f"요소 {n['id']} 의 상세 쪽") for n in map_data["nodes"] if n.get("stages")]
    for parent_id, stages, where in pages:
        columns = {int(n.get("col", 0)) for n in map_data["nodes"] if n.get("parent") == parent_id}
        if stages and columns and len(stages) != len(columns):
            report.hint(STAGE_HINT_CODE, f"{where}: stages 의 이름은 {len(stages)}개인데 요소의 col 값은 {len(columns)}종 "
                        "(이름은 col 값이 작은 열부터 차례로 붙으므로 수를 맞춤)")


# ---------------------------------------------------------------- 실행

def verify(map_data: dict, map_path: Path) -> Report:
    report = Report()
    scope_files = collect_files(scope_from_map(map_data, map_path))
    report.digest = scope_files.digest
    if not scope_files.files:
        report.error("E-SCOPE", "범위에 해당하는 파일이 없음 (scope 의 root, include, exclude 를 확인)")
        return report
    if not check_structure(map_data, report):
        return report
    owners = LineOwners(scope_files)
    assign_lines(map_data, scope_files, owners, report)
    unassigned = check_coverage(scope_files, owners, report)
    check_edges(map_data, scope_files, report)
    check_facts(map_data, scope_files, owners, report)
    hint_edge_candidates(map_data, scope_files, owners, report)
    hint_conditional_blocks(map_data, scope_files, owners, report)
    hint_stage_names(map_data, report)
    # 내부 용어로 보이는 낱말이 분석 대상의 용어인지는 references/writing.md 의 기준으로 모델이 판단한다.
    for code, message in find_text_hints(map_data):
        report.hint(code, message)
    target_total = sum(len(s.target_line_numbers()) for s in scope_files.files.values())
    report.stats = {
        "files": len(scope_files.files),
        "target_lines": target_total,
        "anchored_lines": owners.count_prefix("node:"),
        "excluded_lines": owners.count_prefix("excl:"),
        "unassigned_lines": unassigned,
        "skipped_files": len(scope_files.skipped),
    }
    return report


def percent(part: int, whole: int) -> str:
    return f"{part / whole * 100:.1f}%" if whole else "0.0%"


def print_report(report: Report, show_hints: bool = False) -> None:
    stats = report.stats
    print(f"대조 결과: {'통과' if report.passed else '미통과'}")
    if stats:
        total = stats["target_lines"]
        print(f"범위: 파일 {stats['files']}개, 대상 줄 {total}줄, 지문 {report.digest[:12]}")
        print(f"귀속 {stats['anchored_lines']}줄({percent(stats['anchored_lines'], total)}), "
              f"제외 {stats['excluded_lines']}줄({percent(stats['excluded_lines'], total)}), "
              f"미귀속 {stats['unassigned_lines']}줄")
        by_reason: Dict[str, int] = {}
        for entry in report.exclusions:
            by_reason[entry["reason"]] = by_reason.get(entry["reason"], 0) + entry["lines"]
        if by_reason:
            print("제외 사유별: " + ", ".join(f"{k} {v}줄" for k, v in sorted(by_reason.items(), key=lambda kv: -kv[1])))
    text_hints = [f for f in report.hints if f.code.startswith(TEXT_HINT_PREFIX)]
    rest_hints = [f for f in report.hints if f.code in (REST_HINT_CODE, CONDITIONAL_HINT_CODE)]
    edge_hints = [f for f in report.hints if f.code == EDGE_HINT_CODE]
    if edge_hints and not show_hints:
        print(f"[관계 후보 {len(edge_hints)}건] --hints 로 목록 확인")
    if text_hints:
        # 같은 종류의 참고는 고치는 방법을 한 번만 적고 위치를 모아 보여 준다.
        print(f"[문장 참고 {len(text_hints)}건] references/writing.md 의 기준으로 다시 판단")
        for code in sorted({f.code for f in text_hints}):
            print(f"  {code} {ADVICE.get(code, '')}")
            for finding in [f for f in text_hints if f.code == code][:MAX_LISTED_FINDINGS]:
                print(f"    {finding.message}")
    stage_hints = [f for f in report.hints if f.code == STAGE_HINT_CODE]
    for title, findings in (("오류", report.errors), ("구성 참고", stage_hints), ("범위 참고", rest_hints),
                            ("관계 후보", edge_hints if show_hints else [])):
        if not findings:
            continue
        print(f"[{title} {len(findings)}건]")
        for finding in findings[:MAX_LISTED_FINDINGS]:
            message = finding.message
            if len(message) > MAX_PRINTED_FINDING_CHARS:
                message = message[:MAX_PRINTED_FINDING_CHARS] + " … (--json 으로 전체 확인)"
            print(f"  {finding.code} {message}")
        if len(findings) > MAX_LISTED_FINDINGS:
            print(f"  외 {len(findings) - MAX_LISTED_FINDINGS}건 (--json 으로 전체 확인)")


def main() -> int:
    tolerant_output()
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("map", help="코드 지도 JSON 파일")
    parser.add_argument("--json", action="store_true", help="결과 전체를 JSON 으로 출력")
    parser.add_argument("--hints", action="store_true", help="관계 후보 목록을 함께 출력")
    args = parser.parse_args()
    try:
        map_path = Path(args.map).resolve()
        report = verify(load_map(map_path), map_path)
    except CodeMapError as exc:
        print(f"오류: {exc}", file=sys.stderr)
        return EXIT_INPUT_ERROR
    if args.json:
        print(json.dumps({
            "passed": report.passed, "digest": report.digest, "stats": report.stats,
            "findings": [{"code": f.code, "severity": f.severity.value, "message": f.message}
                         for f in report.findings],
            "node_anchors": {k: [asdict(a) for a in v] for k, v in report.node_anchors.items()},
            "node_lines": report.node_lines, "exclusions": report.exclusions,
        }, ensure_ascii=False, indent=1))
    else:
        print_report(report, show_hints=args.hints)
    return EXIT_PASS if report.passed else EXIT_FAIL


if __name__ == "__main__":
    sys.exit(main())
