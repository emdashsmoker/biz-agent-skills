#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Em Dash Smoker
"""Check the code map against the source code.

Mechanically confirms the two-way match between diagram elements and code.
  From element to code: every code location exists, and the identifier written for it is on those lines.
  From code to element: every target line in scope is assigned to one element or listed in the exclusion list.

Usage:
  python verify_map.py <code map.json> [--hints] [--json]
Exit codes: 0 passed, 1 failed, 2 input error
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

sys.dont_write_bytecode = True   # Leave no run-time by-products in the skill folder.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from codemap_core import (code_only, definition_name_at,  # noqa: E402
                          CodeMapError, ScopeFiles, SourceFile, collect_files, tolerant_output,
                          glob_to_regex, load_map, merge_ranges, scope_from_map, untagged_name)
from inventory import python_definitions  # noqa: E402
from text_hints import ADVICE, find_text_hints  # noqa: E402

MAX_LISTED_FINDINGS = 40
MAX_PRINTED_FINDING_CHARS = 420   # Length of one item on screen. See the --json output for the rest
PREVIEW_CHARS = 60
NEARBY_LINES = 5                  # Lines before and after to check when an identifier is not on the stated lines
MIN_REFERENCE_NAME_CHARS = 3      # Shorter names often appear as fragments of other words, so they do not signal a mention
TEXT_HINT_PREFIX = "H-TEXT"
REST_HINT_CODE, EDGE_HINT_CODE, CONDITIONAL_HINT_CODE = "H-REST", "H-EDGE-CANDIDATE", "H-CONDITIONAL"
ANY_FILE = "*"   # Marks an unresolved location whose file cannot be determined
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
    ERROR = "error"
    HINT = "note"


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
    tier: int = 0        # 0 line range or definition, 1 whole file, 2 glob
    source: str = ""     # original text of a glob location
    claimed: int = -1    # lines actually assigned at this location. -1 before assignment
    span_lines: int = -1  # target lines within the range of this location


@dataclass
class Report:
    findings: List[Finding] = field(default_factory=list)
    digest: str = ""
    stats: Dict[str, object] = field(default_factory=dict)
    node_anchors: Dict[str, List[ResolvedAnchor]] = field(default_factory=dict)
    node_lines: Dict[str, int] = field(default_factory=dict)
    exclusions: List[Dict[str, object]] = field(default_factory=list)
    # Elements with an unresolved location and the file of that location. ANY_FILE if the file cannot be determined, as with a file outside the scope or a glob.
    # Used to report that a rule error based on that file comes from the location error.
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


# ---------------------------------------------------------------- format checks

def _check_shapes(map_data: dict, report: Report) -> bool:
    """Check the types of the entries. Later checks and rendering read the values as lists, objects and strings.

    A map with a string in place of an object, or a single object in place of a list, is reported as an error here.
    """
    before = len(report.errors)

    def text_items(owner: dict, keys: Tuple[str, ...], where: str) -> None:
        for key in keys:
            if owner.get(key) is not None and not isinstance(owner[key], str):
                report.error(FORMAT_ERROR_CODE, f"{where}{key} must be a string")

    def text_list(owner: dict, key: str, where: str) -> None:
        value = owner.get(key)
        if value is not None and not (isinstance(value, list) and all(isinstance(item, str) for item in value)):
            report.error(FORMAT_ERROR_CODE, f"{where}{key} must be a list of strings")

    def object_list(owner: dict, key: str, where: str) -> List[dict]:
        value = owner.get(key)
        if value is None:
            return []
        if not (isinstance(value, list) and all(isinstance(item, dict) for item in value)):
            report.error(FORMAT_ERROR_CODE, f"{where}{key} must be a list of objects (each item wrapped in braces)")
            return []
        return value

    text_items(map_data, ("title", "headline"), "top-level ")
    text_list(map_data, "stages", "top-level ")
    for index, group in enumerate(object_list(map_data, "groups", "top-level ")):
        text_items(group, ("id", "label"), f"groups item {index + 1}: ")
    for index, node in enumerate(object_list(map_data, "nodes", "top-level ")):
        where = f"nodes item {index + 1}: "
        text_items(node, ("id", "label", "summary", "headline", "parent"), where)
        text_list(node, "stages", where)
        object_list(node, "anchors", where)
        for fact in object_list(node, "facts", where):
            text_items(fact, ("text",), where + "facts item: ")
    for index, edge in enumerate(object_list(map_data, "edges", "top-level ")):
        text_items(edge, ("from", "to"), f"edges item {index + 1}: ")
    object_list(map_data, "exclusions", "top-level ")
    return len(report.errors) == before


def check_structure(map_data: dict, report: Report) -> bool:
    """Check the format that later checks rely on. False if there is a format error."""
    if not _check_shapes(map_data, report):
        return False
    before = len(report.errors)
    if map_data.get("kind") not in [k.value for k in MapKind]:
        report.error("E-KIND", "kind must be process or architecture")
    for key in ("title", "headline"):
        if not str(map_data.get(key) or "").strip():
            report.error("E-FIELD", f"top-level {key} is empty")
    groups = map_data.get("groups") or []
    group_ids = [g.get("id") for g in groups]
    if not groups:
        report.error("E-GROUP", "groups is empty")
    elif any(not g.get("id") for g in groups):
        report.error("E-GROUP", "groups has an item without an id (check the map structure for items of another kind mixed in)")
    elif any(not str(g.get("label") or "").strip() for g in groups):
        # The group name is shown at the left of the row, so rendering is not possible without it.
        unnamed = [g["id"] for g in groups if not str(g.get("label") or "").strip()]
        report.error("E-GROUP", f"groups has items with an empty label: {', '.join(unnamed)}")
    elif len(set(group_ids)) != len(group_ids):
        duplicated = sorted({str(g) for g in group_ids if group_ids.count(g) > 1})
        report.error("E-GROUP", f"duplicate id in groups: {', '.join(duplicated)}")
    nodes = map_data.get("nodes") or []
    if not nodes:
        report.error("E-NODE", "nodes is empty")
    seen: Set[str] = set()
    for node in nodes:
        node_id = str(node.get("id") or "")
        if not ID_PATTERN.match(node_id):
            report.error("E-NODE-ID", f"element id '{node_id}' must start with a letter and use at most 8 letters, digits, periods, underscores or hyphens")
            continue
        if node_id in seen:
            report.error("E-NODE-ID", f"duplicate element id '{node_id}'")
        seen.add(node_id)
        for key in ("label", "summary"):
            if not str(node.get(key) or "").strip():
                report.error("E-NODE-FIELD", f"element {node_id}: {key} is empty")
        if node.get("kind") not in [k.value for k in NodeKind]:
            report.error("E-NODE-KIND", f"element {node_id}: kind '{node.get('kind')}' is not an allowed value ({', '.join(k.value for k in NodeKind)})")
        if map_data.get("kind") == MapKind.PROCESS.value and not (
                isinstance(node.get("col"), int) and node["col"] >= 0):
            report.error("E-NODE-FIELD", f"element {node_id}: an element of a process diagram needs col, the stage order (an integer of 0 or more)")
        col = node.get("col")
        if map_data.get("kind") == MapKind.ARCHITECTURE.value and col is not None and (
                isinstance(col, bool) or not isinstance(col, (int, float))):
            # The left-to-right order is set by value, so numbers mixed with strings cannot be compared.
            report.error("E-NODE-FIELD", f"element {node_id}: col in an architecture diagram must be a number (left-to-right order within a layer)")
        if node.get("group") not in group_ids:
            report.error("E-NODE-GROUP", f"element {node_id}: group '{node.get('group')}' is not in groups")
    for node in nodes:
        parent = node.get("parent")
        if parent is not None and parent not in seen:
            report.error("E-NODE-PARENT", f"element {node.get('id')}: parent '{parent}' is not in nodes")
    if len(report.errors) == before:
        _check_tree(nodes, report)
    for index, edge in enumerate(map_data.get("edges") or []):
        for end in ("from", "to"):
            if edge.get(end) not in seen:
                report.error("E-EDGE-END", f"relation {index + 1}: {end} '{edge.get(end)}' is not in nodes")
        if edge.get("from") == edge.get("to"):
            report.error("E-EDGE-END", f"relation {index + 1}: from and to are the same")
    return len(report.errors) == before


def _check_tree(nodes: List[dict], report: Report) -> None:
    by_id = {n["id"]: n for n in nodes}
    tree = children_of(nodes)
    for node in nodes:
        trail, current = set(), node
        while current.get("parent") is not None:
            if current["id"] in trail:
                report.error("E-NODE-PARENT", f"element {node['id']}: the parent chain forms a cycle")
                break
            trail.add(current["id"])
            current = by_id[current["parent"]]
        leaf = is_leaf(node, tree)
        has_anchor = bool(node.get("anchors"))
        if not leaf and has_anchor:
            report.error("E-NODE-ANCHOR", f"element {node['id']}: an element with children has no anchors (the children hold the code locations)")
        if not leaf and not str(node.get("headline") or "").strip():
            report.error("E-NODE-FIELD", f"element {node['id']}: the headline of the detail diagram is empty")
        if leaf and not has_anchor and node.get("kind") != NodeKind.EXTERNAL.value:
            report.error("E-NODE-ANCHOR", f"element {node['id']}: anchors is empty (for a party outside the scope, set kind to external)")


# ---------------------------------------------------------------- location resolution

TIER_RANGE, TIER_FILE, TIER_GLOB = 0, 1, 2


class LineOwners:
    """Record the element or exclusion that each target line is assigned to.

    A line range location takes priority over a whole-file location, and a whole-file location over a glob location.
    A wider location takes only the lines that no narrower location took, so an assignment such as "the rest of this file
    without its test code" needs no list of line ranges. Between locations of the same kind, the inner one takes priority
    if it lies completely inside the other, so a class and one of its methods can go to different places.
    """

    def __init__(self, scope_files: ScopeFiles) -> None:
        self.files = scope_files.files
        self.owner: Dict[str, Dict[int, str]] = {path: {} for path in self.files}
        self.tier: Dict[str, Dict[int, int]] = {path: {} for path in self.files}
        self.span: Dict[str, Dict[int, Tuple[int, int]]] = {path: {} for path in self.files}
        self.group: Dict[str, Dict[int, frozenset]] = {path: {} for path in self.files}

    def claim(self, owner: str, path: str, start: int, end: int, tier: int,
              group: frozenset = frozenset()) -> Tuple[int, List[Tuple[int, str]]]:
        """Assign a range. Returns the number of newly taken lines and the lines that count as overlap errors.

        Lines already assigned stay as they are. A line held by another owner at the same tier is valid only if the range of that owner
        lies completely inside this range, and is an overlap error otherwise.
        A glob location takes whole files one by one, so inside and outside are decided by whether one group
        (the set of files matching the glob) contains the other.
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
        report.error("E-LINES", f"{where}: lines must be two integers, [start line, end line]")
        return None
    start, end = lines
    if not 1 <= start <= end <= len(source.lines):
        report.error("E-LINES", f"{where}: {source.path} has {len(source.lines)} lines but lines is [{start}, {end}]")
        return None
    return (start, end)


def _token_present(token: str, source: SourceFile, start: int, end: int) -> bool:
    return token in source.text_of(start, end)


def _resolve_symbol(symbol: str, source: SourceFile) -> Optional[Tuple[int, int]]:
    """Find a location written with symbol only, without lines, in the definition list (Python files)."""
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
            report.error("E-ANCHOR-FILE", f"{where}: no file in scope matches glob '{anchor['glob']}'")
        return [ResolvedAnchor(p, 1, max(len(scope_files.files[p].lines), 1), whole_file=True,
                               tier=TIER_GLOB, source=str(anchor["glob"])) for p in paths]
    path = str(anchor.get("file") or "")
    source = scope_files.files.get(path)
    if source is None:
        reason = next((item["reason"] for item in scope_files.skipped if item["path"] == path), "")
        detail = f"file not read: {reason}" if reason else "check include and exclude in scope and the spelling of the path"
        report.error("E-ANCHOR-FILE", f"{where}: '{path}' is not a file in scope ({detail})")
        return []
    symbol = anchor.get("symbol")
    if anchor.get("lines") is None and symbol:
        span = _resolve_symbol(str(symbol), source)
        if span is None:
            # For files other than Python, the cause is the choice of form and not the definition name, so the form to use is reported at once.
            if source.language != "Python":
                report.error("E-ANCHOR-SYMBOL", f"{where}: {path} is not recognized as a Python file, so the symbol-only form cannot be used "
                             "(write a line range location with both lines and symbol, and a whole-file location without symbol). The lines of this location are not assigned, so unassigned lines and rule evidence errors may appear with it")
                return []
            report.error("E-ANCHOR-SYMBOL", f"{where}: definition '{symbol}' does not resolve to one definition in {path} (use the name-only form for Python files. For other languages and duplicate names, add lines. "
                                              "In a Python file, write the name as in the inventory definitions)"
                         + (f". {source.cache['python_parse_error']}. Add both lines and symbol, or run with a newer Python"
                            if source.cache.get("python_parse_error") else ""))
            return []
        return [ResolvedAnchor(path, span[0], span[1], str(symbol))]
    span = _lines_of(anchor, source, where, report)
    if span is None:
        return []
    if symbol and not _token_present(str(symbol), source, *span):
        first, last = max(1, span[0] - NEARBY_LINES), min(len(source.lines), span[1] + NEARBY_LINES)
        near = [n for n in range(first, last + 1) if _token_present(str(symbol), source, n, n)]
        note = (f"this identifier is on line {', '.join(str(n) for n in near[:3])}, so widen the line range or use an identifier inside it" if near
                else "check the line range or identifier against the source again")
        report.error("E-ANCHOR-TOKEN", f"{where}: '{symbol}' is not in {path} lines {span[0]}-{span[1]} ({note}). "
                     "The lines of this location are not assigned, so unassigned lines and rule evidence errors may appear with it")
        return []
    whole = anchor.get("lines") is None
    return [ResolvedAnchor(path, span[0], span[1], str(symbol) if symbol else None,
                           whole_file=whole, tier=TIER_FILE if whole else TIER_RANGE)]


def _python_rest_names(source: SourceFile, is_rest) -> List[Tuple[str, str]]:
    """List of (display name, search name) for function definitions that lie entirely in the rest."""
    return [(str(d["name"]), str(d["name"]).split(".")[-1]) for d in python_definitions(source)
            if d["kind"] != "class"
            and all(is_rest(n) for n in range(d["start"], d["end"] + 1) if source.is_target(n))]


def _brace_rest_names(source: SourceFile, is_rest) -> List[Tuple[str, str]]:
    """Estimate the names of function definitions and function-like macros in the rest, for languages other than Python."""
    names = []
    for n in range(1, len(source.lines) + 1):
        if source.is_target(n) and is_rest(n):
            name = definition_name_at(source, n)
            if name:
                names.append((name, name))
    return names


def _referenced_rest_definitions(source: SourceFile, owner: str, owners: LineOwners) -> str:
    """Report definitions excluded as the rest whose names are mentioned by code assigned to elements.

    This is a clue to omissions that the exclusion reason alone does not show. Other definitions with the same name may be included.
    Python uses the definition list, and other languages use definition names estimated from line shape.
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
            # Only attribute access (.name) and direct calls (name followed by a parenthesis) count as a mention. A variable with the same word does not.
            used = rf"\.{re.escape(short)}(?![A-Za-z0-9_])|(?<![A-Za-z0-9_.]){re.escape(short)}\s*\("
        else:
            # Assigning a function pointer and registering a callback also count, so the name appearing as a word is a mention.
            used = rf"(?<![A-Za-z0-9_-]){re.escape(short)}(?![A-Za-z0-9_-])"
        if re.search(used, node_text):
            names.append(shown)
    if not names:
        return ""
    # Screen output is cut by length, and the --json output holds all of it.
    return f". Definitions in the rest whose names are mentioned by code shown in the diagram: {', '.join(names)} (some may be other definitions with the same name)"


def assign_lines(map_data: dict, scope_files: ScopeFiles, owners: LineOwners, report: Report) -> None:
    """Assign the code locations of the elements and the exclusion list, starting from the narrowest."""
    tree = children_of(map_data["nodes"])
    claims = []      # (tier, owner, location text, resolved location, exclusion record, file set of the glob)

    def glob_group(items: List[ResolvedAnchor]) -> frozenset:
        return frozenset(i.file for i in items) if items and items[0].tier == TIER_GLOB else frozenset()

    for node in map_data["nodes"]:
        if not is_leaf(node, tree):
            continue
        resolved: List[ResolvedAnchor] = []
        for index, anchor in enumerate(node.get("anchors") or []):
            where = f"element {node['id']} location {index + 1}"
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
        where = f"exclusion {index + 1}"
        reason = str(entry.get("reason") or "").strip()
        if not reason:
            report.error("E-EXCLUSION", f"{where}: reason is empty")
            continue
        items = resolve_anchor(entry, scope_files, where, report)
        for item in items:
            record = {"reason": reason, "file": item.file, "start": item.start, "end": item.end,
                      "whole_file": item.whole_file, "source": item.source, "lines": 0}
            report.exclusions.append(record)
            claims.append((item.tier, f"excl:{reason}", where, item, record, glob_group(items)))
    narrow_first = sorted(claims, key=lambda claim: (claim[0], len(claim[5]) or claim[3].end - claim[3].start))
    rest_exclusions = []   # Exclusions that took the rest of a file. Reported as notes after all assignment ends.
    for tier, owner, where, item, record, group in narrow_first:
        claimed, clashes = owners.claim(owner, item.file, item.start, item.end, tier, group)
        if clashes:
            line_no, other = clashes[0]
            kind, name = other.split(":", 1)
            other_text = f"element {name}" if kind == "node" else f"an exclusion (reason '{name}')"
            report.error("E-OVERLAP", f"{where}: {len(clashes)} lines including {item.file} line {line_no} also belong to {other_text} "
                                      "(a line is assigned to one place only. A narrower location takes priority over a wider one, and between locations of the same kind "
                                      "the inner one takes priority only if it lies completely inside the other. A partial overlap or an identical range is an error)")
        # Lines taken first by a narrower location are not assigned to this location. Both values are kept so that the code reference tables can show the difference.
        target = scope_files.files[item.file].is_target
        item.claimed, item.span_lines = claimed, sum(1 for n in range(item.start, item.end + 1) if target(n))
        if record is not None:
            record["lines"], record["span_lines"] = claimed, item.span_lines
            if tier != TIER_RANGE and claimed and owners.has_prefix(item.file, "node:"):
                rest_exclusions.append((where, owner, item, record))
    for where, owner, item, record in rest_exclusions:
        report.hint(REST_HINT_CODE, f"{where}: the remaining {record['lines']} lines of {item.file} not assigned to any element were excluded with the reason '{record['reason']}'. "
                              "Check the definition list or the file content for definitions or settings in the rest that relate to the purpose of the diagram"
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
            report.error("E-UNASSIGNED", f"{path} lines {start}-{end} are unassigned: {preview}")
    return total_unassigned


def _merge_over_blank(line_numbers: List[int], source: SourceFile) -> List[Tuple[int, int]]:
    """Shorten the list by merging unassigned ranges with only blank lines between them."""
    merged: List[Tuple[int, int]] = []
    for start, end in merge_ranges(line_numbers):
        if merged and not any(source.is_target(n) for n in range(merged[-1][1] + 1, start)):
            merged[-1] = (merged[-1][0], end)
        else:
            merged.append((start, end))
    return merged


# ---------------------------------------------------------------- evidence checks


def _check_evidence(entry: dict, scope_files: ScopeFiles, where: str,
                    report: Report) -> Optional[ResolvedAnchor]:
    """Check the evidence location of relations and business rules. The identifier must be on those lines."""
    path = str(entry.get("file") or "")
    source = scope_files.files.get(path)
    token = str(entry.get("token") or "")
    if source is None or not token or entry.get("lines") is None:
        report.error("E-EVIDENCE", f"{where}: evidence needs file (in scope), lines and token")
        return None
    span = _lines_of(entry, source, where, report)
    if span is None:
        return None
    if not _token_present(token, source, *span):
        # Nearby lines are checked too, to tell a line number off by one or two from a misspelled identifier.
        first, last = max(1, span[0] - NEARBY_LINES), min(len(source.lines), span[1] + NEARBY_LINES)
        near = [n for n in range(first, last + 1) if _token_present(token, source, n, n)]
        note = (f" (this identifier is on line {', '.join(str(n) for n in near[:3])})" if near
                else f" (not found within {NEARBY_LINES} lines before or after either, so check the spelling of the identifier and the file)")
        report.error("E-EVIDENCE", f"{where}: '{token}' is not in {path} lines {span[0]}-{span[1]}{note}")
        return None
    return ResolvedAnchor(path, span[0], span[1], token)


def check_edges(map_data: dict, scope_files: ScopeFiles, report: Report) -> None:
    for index, edge in enumerate(map_data.get("edges") or []):
        where = f"relation {index + 1} ({edge.get('from')} → {edge.get('to')})"
        evidence = edge.get("evidence")
        if not isinstance(evidence, dict):
            report.error("E-EVIDENCE", f"{where}: no evidence (point to the line that shows the relation, such as a call, an import, or reading or writing data)")
            continue
        _check_evidence(evidence, scope_files, where, report)


def check_facts(map_data: dict, scope_files: ScopeFiles, owners: LineOwners,
                report: Report) -> None:
    for node in map_data["nodes"]:
        for index, fact in enumerate(node.get("facts") or []):
            where = f"element {node['id']} business rule {index + 1}"
            if not str(fact.get("text") or "").strip():
                report.error("E-FACT", f"{where}: text is empty")
                continue
            found = _check_evidence(fact, scope_files, where, report)
            if found is None:
                continue
            outside = [n for n in range(found.start, found.end + 1)
                       if scope_files.files[found.file].is_target(n)
                       and owners.owner[found.file].get(n) != f"node:{node['id']}"]
            if outside:
                # A narrower location takes priority over a wider one, so the owner that took the line is reported too.
                holder = owners.owner[found.file].get(outside[0], "")
                kind, _, name = holder.partition(":")
                taken = (f" (line {outside[0]} is assigned to element {name})" if kind == "node"
                         else f" (line {outside[0]} belongs to an exclusion)" if holder else f" (line {outside[0]} is not assigned to any element)")
                # If a location of the element is not resolved, its lines are assigned nowhere and this error follows. The cause is reported with it.
                failed_files = report.unresolved_nodes.get(node["id"], set())
                cause = (" (fix the code location error of this element first)"
                         if found.file in failed_files or ANY_FILE in failed_files else "")
                report.error("E-FACT", f"{where}: evidence {found.file} lines {found.start}-{found.end} is outside the code locations of this element{taken}{cause}")


def _subtree(node_id: object, tree: Dict[Optional[str], List[dict]]) -> Set[object]:
    """Return the ids of an element and all elements below it. An element already seen is not visited again, so this ends even if parent forms a cycle."""
    found: Set[object] = set()
    pending = [node_id]
    while pending:
        current = pending.pop()
        if current not in found:
            found.add(current)
            pending.extend(child.get("id") for child in tree.get(current, []))
    return found


def _evidence_line(evidence: object, scope_files: ScopeFiles) -> Optional[Tuple[str, int]]:
    """Return the representative line of relation evidence, the first line in the evidence range that holds the token.

    Evidence is one line that shows the relation and the token on that line. Taking the whole range as evidence would also count
    a real call made by another element inside a wide range. Malformed evidence is reported by the relation check, so this returns None.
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
    """Report pairs where the code of one element mentions an identifier of another element but no relation exists.

    Other identifiers with the same name are caught too, so this is a note and not an error.
    """
    parent_of = {n.get("id"): n.get("parent") for n in map_data.get("nodes") or [] if isinstance(n, dict)}

    def lineage(node_id: object) -> List[object]:
        chain, seen = [], set()
        while node_id is not None and node_id not in seen:
            seen.add(node_id)
            chain.append(node_id)
            node_id = parent_of.get(node_id)
        return chain

    # A relation between parent elements stands for relations between their children, so those child pairs are not reported as candidates again.
    linked = {frozenset((a, b)) for e in map_data.get("edges") or [] if isinstance(e, dict)
              for a in [e.get("from")] for b in [e.get("to")]}
    declared = [(e.get("from"), e.get("to")) for e in map_data.get("edges") or [] if isinstance(e, dict)]

    def covered(one: object, other: object) -> bool:
        """Decide whether a relation already exists between two elements or their parents."""
        mine, theirs = lineage(one), lineage(other)
        return any((src in mine and dst in theirs) or (src in theirs and dst in mine) for src, dst in declared)

    # A mention on the evidence line of another relation, naming an element of that relation or its child, is already in the map (a registration line in a table, for example).
    # Candidates target elements without children, so the evidence line of a relation between parents is passed down to their children.
    tree = children_of([n for n in map_data.get("nodes") or [] if isinstance(n, dict)])
    evidence_lines: Dict[object, Set[Tuple[str, int]]] = {}
    for edge in map_data.get("edges") or []:
        line = _evidence_line(edge.get("evidence") if isinstance(edge, dict) else None, scope_files)
        if line is not None:
            for node_id in _subtree(edge.get("from"), tree) | _subtree(edge.get("to"), tree):
                evidence_lines.setdefault(node_id, set()).add(line)

    # For an element with a whole-file location, only the lines it actually took are read. Lines taken by another element are the code of that element.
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
        # From forms such as 'fn run' and 'Product.allocate', only the last identifier is used.
        # Identifiers in natural language documents are common words that often appear in the text of other elements, so they are not used for candidates.
        # An identifier of three or more words is a code fragment, and its last word is not the name of the element.
        names = {re.split(r"[\s.:]+", a.symbol.strip())[-1] for a in anchors if a.symbol and not a.whole_file
                 and len(a.symbol.split()) <= 2
                 and Path(untagged_name(a.file)).suffix.lower() not in PROSE_SUFFIXES}
        for name in names:
            # A symbol made only of marks, and short names left as word fragments such as 'so' and 'no', are left out.
            # Keywords and common words appear in any code, so they are not used as names that point to an element.
            # Language convention names such as __init__ exist in every class and give no clue to a call.
            if (re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name) and len(name) >= MIN_REFERENCE_NAME_CHARS
                    and name.lower() not in CANDIDATE_STOP_NAMES and not name.startswith("__")):
                name_targets.setdefault(name, []).append(target_id)
    if not name_targets and len(report.node_anchors) > 1:
        report.hint(EDGE_HINT_CODE, "no identifier to derive relation candidates from (write an identifier on those lines as symbol in a line range location to get candidates)")
    for name in sorted(name_targets):
        targets = name_targets[name]
        pattern = re.compile(r"(?<![A-Za-z0-9_])" + re.escape(name) + r"(?![A-Za-z0-9_])")
        for target_id in targets:
            sources, first_mentions = [], []
            for source_id, text in texts.items():
                pair = frozenset((source_id, target_id))
                # A mention by an element with the same name usually points to its own definition, so it is left out of the candidates.
                if source_id in targets or pair in linked or covered(source_id, target_id) or not pattern.search(text):
                    continue
                mention = next(((path, line_no) for path, line_no, code in positions[source_id] if pattern.search(code)
                                and (path, line_no) not in evidence_lines.get(target_id, ())), None)
                if mention:
                    linked.add(pair)
                    sources.append(source_id)
                    first_mentions.append(f"{source_id} {mention[0]} line {mention[1]}")
            if not sources:
                continue
            # If several elements use the same name, the name alone does not decide the target, so this is reported too.
            shared = [other for other in targets if other != target_id]
            note = f" (the same name is also in element {', '.join(shared)}, so confirm the target in the code)" if shared else ""
            # Whether a mention is a call or a word in an address or message string is written differently in each language, so the position is reported for reading the line.
            note += f" (mentioned at: {'; '.join(first_mentions)})"
            report.hint(EDGE_HINT_CODE,
                        f"the code of element {', '.join(sources)} mentions '{name}' of element {target_id} but there is no relation{note}")
    _hint_excluded_entry_files(name_targets, scope_files, owners, report)


def _hint_excluded_entry_files(name_targets: Dict[str, List[str]], scope_files: ScopeFiles, owners: LineOwners,
                               report: Report) -> None:
    """Report a code file excluded as a whole that calls an identifier of an element.

    A file with no element lines does not appear in the scope notes. If it is the entry point that starts the requested process (a subscription, a scheduled run and so on),
    this note prompts a second look at the exclusion reason. An import is not a call, so only lines where a parenthesis follows the name are read.
    """
    for path in sorted(owners.owner):
        source = scope_files.files[path]
        line_owners = owners.owner[path]
        # A function prototype in a header looks like a call but is a declaration, so it is left out when judging entry points.
        if not line_owners or Path(untagged_name(path)).suffix.lower() in PROSE_SUFFIXES | HEADER_SUFFIXES:
            continue
        if not all(owner.startswith("excl:") for owner in line_owners.values()):
            continue
        text = "\n".join(code_only(source, line) for line in source.lines)
        called = [name for name in sorted(name_targets)
                  if re.search(r"(?<![A-Za-z0-9_])" + re.escape(name) + r"\s*\(", text)]
        if called:
            targets = sorted({target for name in called for target in name_targets[name]})
            shown = ", ".join(f"'{name}'" for name in called[:3]) + (" and others" if len(called) > 3 else "")
            report.hint(EDGE_HINT_CODE, f"code in {path}, a file excluded as a whole, calls {shown} of element {', '.join(targets[:5])} "
                                        "(if the requested process starts in this file, add it as an element)")


CANDIDATE_STOP_NAMES = frozenset(
    "class struct interface enum function def func return true false null none nil self this new import export "
    "const let var public private protected static final void main index name type value data item list get set "
    "init create update delete add remove run start stop open close read write call handle process "
    "error failed success result status config options args params "
    "else elif for while switch case try catch except finally with async await yield break continue default "
    "endif ifdef ifndef define undef include".split())   # the last six words are preprocessor and assembler directives
PROSE_SUFFIXES = frozenset({".md", ".markdown", ".txt", ".rst", ".adoc"})
HEADER_SUFFIXES = frozenset({".h", ".hh", ".hpp", ".hxx"})
PREPROCESSOR_LANGUAGES = frozenset({"C", "C++", "C/C++ header", "Objective-C", "Pro*C", "C#", "Swift", "Assembly"})
DIRECTIVE = re.compile(r"\s*#\s*(ifdef|ifndef|if|elif|elseif|else|endif)\b(.*)")
# Conditional assembly directives. Spelling differs by tool, so words of the if family at the line start are checked (#if, .ifeq, %ifidni, if, IFDEF and so on).
# A line with a space between the mark and the word can be a comment that starts with '#', so it is not taken as a directive.
ASSEMBLY_DIRECTIVE = re.compile(r"^\s*([#.%]?)(if[a-z0-9]*|else|elif|elseif|elsif|endif|endc|eif)\b(.*)$", re.IGNORECASE)
# Every word of the if family with a mark (#, ., %) is a directive that opens a condition. In dialects without a mark, it cannot be told
# from a label of the same shape, so only words known to be directives are checked.
BARE_ASSEMBLY_CONDITIONALS = frozenset("ifdef ifndef ifconst ifnconst ifidn ifdif ifnb ifb ife if".split())
ASSEMBLY_BLOCK_ENDS = frozenset({"endif", "endc", "eif"})
LEADING_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
# Spaces around parentheses are accepted once each (so that time does not grow with the square of the line length on long runs of spaces).
NOT_DEFINED_CONDITION = re.compile(r"!\s*defined\s*(?:\(\s*)?([A-Za-z_][A-Za-z0-9_]*)\s*\)?")
OPENING_DIRECTIVES = ("if", "ifdef", "ifndef")


ASSEMBLY_BLOCK_TURNS = frozenset("else elif elseif elsif".split())   # directives that switch branches


def _conditional_directive(source: SourceFile, line: str) -> Optional[Tuple[str, str, str]]:
    """Return (kind, condition, text) for a directive that opens or closes a conditional block. The kind is if, ifdef, ifndef, endif and so on."""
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
    """'#define X' right after '#ifndef X' or '#if !defined(X)' is a guard against duplicate definition.

    A line with a comment after '#ifndef X' is the same declaration, so only the first name in the condition is checked.
    """
    if kind == "ifndef":
        named = LEADING_NAME.match(condition)
        name = named.group(0) if named else ""
    else:
        named = NOT_DEFINED_CONDITION.fullmatch(condition)
        name = named.group(1) if named else ""
    return bool(name) and re.match(rf"\s*#\s*define\s+{re.escape(name)}\b", following) is not None


def _close_branch(block: dict, end: int) -> None:
    """Close one branch of a conditional block. Only branches that hold element lines are kept."""
    if block["nodes"]:
        block["parts"].append((block["start"], end, ", ".join(sorted(block["nodes"]))))
        block["nodes"] = set()


def hint_conditional_blocks(map_data: dict, scope_files: ScopeFiles, owners: LineOwners, report: Report) -> None:
    """Report by condition when lines assigned to an element sit inside a conditional compilation block of the preprocessor.

    Which branch is built depends on the build configuration and cannot be decided from the code alone, so it is reported as a note.
    Header include guards and C++ linkage declarations have nothing to do with the business, so they are not reported.
    """
    # Conditions whose handling is settled are written in scope.reviewed_conditions of the map and are not reported again.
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
                # Directives of the else family switch branches. The block is split by branch to show which branch holds the element lines.
                _close_branch(stack[-1], line_no - 1)
                stack[-1]["start"] = line_no
            elif kind == "endif" and stack:
                block = stack.pop()
                _close_branch(block, line_no)
                if block["parts"] and not block["skip"]:
                    places.setdefault(block["condition"], []).extend(
                        f"{path} lines {start}-{end} (element {nodes})" for start, end, nodes in block["parts"])
    skipped = [condition for condition in places if any(text in condition for text in reviewed)]
    if skipped:
        report.hint(CONDITIONAL_HINT_CODE, f"{len(skipped)} conditions of conditional compilation blocks not reported because they match scope.reviewed_conditions")
    for condition, found_places in places.items():
        if condition in skipped:
            continue
        report.hint(CONDITIONAL_HINT_CODE,
                    f"element lines sit inside the conditional compilation block '{condition}' "
                    f"(handle it by branch type in references/c-family.md): {', '.join(found_places)}")


def hint_stage_names(map_data: dict, report: Report) -> None:
    """Report when the number of stage names in a process diagram differs from the number of stage columns. Extra columns are drawn without a name."""
    if map_data.get("kind") != MapKind.PROCESS.value:
        return
    pages = [(None, map_data.get("stages"), "overview page")]
    pages += [(n["id"], n.get("stages"), f"detail page of element {n['id']}") for n in map_data["nodes"] if n.get("stages")]
    for parent_id, stages, where in pages:
        columns = {int(n.get("col", 0)) for n in map_data["nodes"] if n.get("parent") == parent_id}
        if stages and columns and len(stages) != len(columns):
            report.hint(STAGE_HINT_CODE, f"{where}: stages has {len(stages)} names but the elements have {len(columns)} different col values "
                        "(names go to columns in ascending col order, so make the numbers match)")


# ---------------------------------------------------------------- run

def verify(map_data: dict, map_path: Path) -> Report:
    report = Report()
    scope_files = collect_files(scope_from_map(map_data, map_path))
    report.digest = scope_files.digest
    if not scope_files.files:
        report.error("E-SCOPE", "no file matches the scope (check root, include and exclude in scope)")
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
    # Whether a word that looks like an internal term is a term of the analyzed code is judged by the model under references/writing.md.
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
    print(f"Verification result: {'passed' if report.passed else 'failed'}")
    if stats:
        total = stats["target_lines"]
        print(f"Scope: {stats['files']} files, {total} target lines, digest {report.digest[:12]}")
        print(f"Assigned {stats['anchored_lines']} lines ({percent(stats['anchored_lines'], total)}), "
              f"excluded {stats['excluded_lines']} lines ({percent(stats['excluded_lines'], total)}), "
              f"unassigned {stats['unassigned_lines']} lines")
        by_reason: Dict[str, int] = {}
        for entry in report.exclusions:
            by_reason[entry["reason"]] = by_reason.get(entry["reason"], 0) + entry["lines"]
        if by_reason:
            print("Excluded by reason: " + ", ".join(f"{k} {v} lines" for k, v in sorted(by_reason.items(), key=lambda kv: -kv[1])))
    text_hints = [f for f in report.hints if f.code.startswith(TEXT_HINT_PREFIX)]
    rest_hints = [f for f in report.hints if f.code in (REST_HINT_CODE, CONDITIONAL_HINT_CODE)]
    edge_hints = [f for f in report.hints if f.code == EDGE_HINT_CODE]
    if edge_hints and not show_hints:
        print(f"[Relation candidates: {len(edge_hints)}] list them with --hints")
    if text_hints:
        # For notes of the same kind, the fix is written once and the positions are listed together.
        print(f"[Text notes: {len(text_hints)}] judge each again under references/writing.md")
        for code in sorted({f.code for f in text_hints}):
            print(f"  {code} {ADVICE.get(code, '')}")
            for finding in [f for f in text_hints if f.code == code][:MAX_LISTED_FINDINGS]:
                print(f"    {finding.message}")
    stage_hints = [f for f in report.hints if f.code == STAGE_HINT_CODE]
    for title, findings in (("Errors", report.errors), ("Structure notes", stage_hints), ("Scope notes", rest_hints),
                            ("Relation candidates", edge_hints if show_hints else [])):
        if not findings:
            continue
        print(f"[{title}: {len(findings)}]")
        for finding in findings[:MAX_LISTED_FINDINGS]:
            message = finding.message
            if len(message) > MAX_PRINTED_FINDING_CHARS:
                message = message[:MAX_PRINTED_FINDING_CHARS] + " … (see all with --json)"
            print(f"  {finding.code} {message}")
        if len(findings) > MAX_LISTED_FINDINGS:
            print(f"  and {len(findings) - MAX_LISTED_FINDINGS} more (see all with --json)")


def main() -> int:
    tolerant_output()
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("map", help="code map JSON file")
    parser.add_argument("--json", action="store_true", help="print the full result as JSON")
    parser.add_argument("--hints", action="store_true", help="also print the list of relation candidates")
    args = parser.parse_args()
    try:
        map_path = Path(args.map).resolve()
        report = verify(load_map(map_path), map_path)
    except CodeMapError as exc:
        print(f"Error: {exc}", file=sys.stderr)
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
