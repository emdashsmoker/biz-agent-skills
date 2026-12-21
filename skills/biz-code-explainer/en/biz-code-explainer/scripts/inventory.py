#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Em Dash Smoker
"""Build the inventory of code in the analysis scope.

Use it to learn the size and units of the scope before writing the code map.
For Python files, the definition list is also extracted with the standard library ast.

Usage:
  python inventory.py --root <folder> [--include GLOB ...] [--exclude GLOB ...] [--out inventory.json]
  python inventory.py --map <code map.json> [--out inventory.json]
Result: a summary on stdout and the full list (JSON) in the --out file
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
import warnings
from collections import Counter
from pathlib import Path
from typing import Dict, List

sys.dont_write_bytecode = True   # Leave no run-time by-products in the skill folder.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from codemap_core import (ASSIGNED_FUNCTION_LANGUAGES, DEFAULT_EXCLUDED_DIRS, KEYWORD_DEFINITIONS, KEYWORD_TYPE_DEFINITIONS,  # noqa: E402
                          SHAPE_LANGUAGES,
                          type_name_at, definition_name_at,
                          CodeMapError, DEFAULT_INCLUDE, Scope, ScopeFiles, tolerant_output,
                          SourceFile, collect_files, load_map, prepare_output, scope_from_map)

SUMMARY_LARGEST_FILES = 15
EXIT_OK, EXIT_INPUT_ERROR = 0, 2


def python_definitions(source: SourceFile) -> List[Dict[str, object]]:
    """Return the class and function definitions of a Python file with their line ranges.

    Verification searches this list for every location written as a definition name. The result is kept so that each file is parsed once.
    """
    cached = source.cache.get("python_definitions")
    if cached is None:
        cached = source.cache["python_definitions"] = _parse_python_definitions(source)
    return cached


def _parse_python_definitions(source: SourceFile) -> List[Dict[str, object]]:
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")   # Syntax warnings of the analyzed code are not part of the scope survey output.
            tree = ast.parse("\n".join(source.lines))
    except (SyntaxError, ValueError, RecursionError) as error:
        # Parsing fails if the analyzed code uses newer syntax than the running Python. The cause is kept so that verification and the inventory can report it.
        version = ".".join(str(part) for part in sys.version_info[:2])
        line = getattr(error, "lineno", None)
        source.cache["python_parse_error"] = f"the running Python {version} cannot parse this file" + (f" (line {line})" if line else "")
        return []
    found: List[Dict[str, object]] = []

    def visit(node: ast.AST, prefix: str) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                qualname = f"{prefix}{child.name}"
                # Decorators are part of the definition, so the start line includes them.
                start = min([child.lineno] + [d.lineno for d in child.decorator_list])
                kind = "class" if isinstance(child, ast.ClassDef) else "function"
                found.append({"kind": kind, "name": qualname,
                              "start": start, "end": child.end_lineno})
                visit(child, qualname + ".")
            elif isinstance(child, (ast.stmt, ast.excepthandler)) or type(child).__name__ == "match_case":
                visit(child, prefix)   # Definitions inside conditionals and exception handling belong to the same namespace.

    visit(tree, "")
    return found


def outline_definitions(source: SourceFile) -> List[Dict[str, object]]:
    """Return estimated names and start lines of definitions in languages other than Python.

    Only the shape of each line is checked, without parsing, so end lines are not included. The list helps find where to read in a large file.
    """
    found: List[Dict[str, object]] = []
    shape = source.language in SHAPE_LANGUAGES or source.language in ASSIGNED_FUNCTION_LANGUAGES
    keyword_type = KEYWORD_TYPE_DEFINITIONS.get(source.language)
    for line_no, line in enumerate(source.lines, 1):
        if not source.is_target(line_no):
            continue
        indent = len(line) - len(line.lstrip())
        keyword_match = keyword_type.match(line) if keyword_type else None
        type_name = keyword_match.group(1) if keyword_match else type_name_at(line) if shape else None
        if type_name:
            found.append({"kind": "class", "name": type_name, "start": line_no, "indent": indent})
            continue
        name = definition_name_at(source, line_no)
        if name:
            # An assembly label can point to a function or a data table, so its kind is written as label.
            kind = {"SQL": "definition", "Assembly": "label"}.get(source.language, "function")
            found.append({"kind": kind,
                          "name": name, "start": line_no, "indent": indent})
    return found


def build_inventory(scope: Scope, scope_files: ScopeFiles) -> dict:
    files = []
    for path in sorted(scope_files.files):
        source = scope_files.files[path]
        entry = {
            "path": path,
            "language": source.language,
            "lines": len(source.lines),
            "target_lines": len(source.target_line_numbers()),
            "sha256": source.sha256,
        }
        if source.language == "Python":
            entry["definitions"] = python_definitions(source)
            if source.cache.get("python_parse_error"):
                entry["definitions_note"] = source.cache["python_parse_error"] + ". Write code locations with lines and symbol"
        elif (source.language in KEYWORD_DEFINITIONS or source.language in ASSIGNED_FUNCTION_LANGUAGES
              or source.language in SHAPE_LANGUAGES):
            entry["definitions"] = outline_definitions(source)
        files.append(entry)
    return {
        "root": str(scope.root),
        "include": list(scope.include),
        "exclude": list(scope.exclude),
        "digest": scope_files.digest,
        "totals": {
            "files": len(files),
            "lines": sum(f["lines"] for f in files),
            "target_lines": sum(f["target_lines"] for f in files),
        },
        "files": files,
        "skipped": scope_files.skipped,
        "unmatched_patterns": scope_files.unmatched_patterns,
        "default_excluded": scope_files.default_excluded,
    }


def print_summary(inventory: dict, default_excludes: bool) -> None:
    totals = inventory["totals"]
    print(f"Scope root: {inventory['root']}")
    print(f"{totals['files']} files, {totals['lines']} lines, {totals['target_lines']} target lines (blank lines excluded)")
    print(f"Scope digest: {inventory['digest'][:12]}")
    by_language: Counter = Counter()
    by_top_dir: Counter = Counter()
    for entry in inventory["files"]:
        by_language[entry["language"]] += entry["target_lines"]
        top = entry["path"].split("/")[0] if "/" in entry["path"] else "(root)"
        by_top_dir[top] += entry["target_lines"]
    print("Target lines by language: " + ", ".join(f"{k} {v}" for k, v in by_language.most_common()))
    print("Target lines by top-level folder: " + ", ".join(f"{k} {v}" for k, v in by_top_dir.most_common()))
    largest = sorted(inventory["files"], key=lambda f: -f["target_lines"])[:SUMMARY_LARGEST_FILES]
    print(f"Top {len(largest)} files by target lines:")
    for entry in largest:
        definitions = entry.get("definitions")
        suffix = f", {len(definitions)} definitions" if definitions is not None else ""
        print(f"  {entry['path']} ({entry['target_lines']} target lines, {entry['lines']} lines{suffix})")
    # With default exclusion on, a pattern that points to a default excluded folder is empty because of the exclusion and not its syntax, so it is reported separately.
    # With default exclusion off, that folder is matched too, so the pattern is reported with the same cause as other patterns.
    default_dir_patterns = [p for p in inventory["unmatched_patterns"] if default_excludes
                            and any(part in DEFAULT_EXCLUDED_DIRS for part in re.split(r"[\\/]", p))]
    if default_dir_patterns:
        # A scope given by --root is lifted by the command line option and one given by --map by scope in the map, so both ways are shown.
        print("Patterns with no matching file because they point to a default excluded folder: " + ", ".join(default_dir_patterns)
              + " (this folder is excluded even if not listed. To include it, set --no-default-excludes or \"default_excludes\": false in scope)")
    other_patterns = [p for p in inventory["unmatched_patterns"] if p not in default_dir_patterns]
    if other_patterns:
        print("Scope patterns with no matching file: " + ", ".join(other_patterns)
              + " ('*' does not cross folder boundaries. Put '**/' in front to include subfolders."
              + " Brackets are matched literally, so split '*.[ch]' into '*.c' and '*.h')")
    if inventory.get("default_excluded"):
        listed = ", ".join(f"{item['path']} ({item['code_files']} code files)" for item in inventory["default_excluded"][:10])
        print(f"Default excluded folders that hold code files ({len(inventory['default_excluded'])}): {listed}"
              " (if a folder holds source and not build output, include it with --no-default-excludes or \"default_excludes\": false in scope)")
    if inventory["skipped"]:
        print(f"Files not read: {len(inventory['skipped'])} (full list in skipped of the --out file)")
    unparsed = [entry for entry in inventory["files"] if entry.get("definitions_note")]
    if unparsed:
        listed = ", ".join(entry["path"] for entry in unparsed[:5]) + (" and others" if len(unparsed) > 5 else "")
        print(f"Python files without a definition list: {len(unparsed)}: {listed} ({unparsed[0]['definitions_note']})")


def main() -> int:
    tolerant_output()
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--root", help="root folder of the analysis scope")
    parser.add_argument("--include", action="append", help="path glob to include (repeatable)")
    parser.add_argument("--exclude", action="append", help="path glob to exclude (repeatable)")
    parser.add_argument("--no-default-excludes", action="store_true",
                        help="also include default excluded folders such as build, dist and target (use with --root)")
    parser.add_argument("--map", help="code map file to read the scope from (use in place of --root)")
    parser.add_argument("--out", help="path of the JSON file for the full list")
    args = parser.parse_args()
    try:
        if args.map:
            map_path = Path(args.map).resolve()
            scope = scope_from_map(load_map(map_path), map_path)
        elif args.root:
            scope = Scope(root=Path(args.root).resolve(),
                          include=tuple(args.include or DEFAULT_INCLUDE),
                          exclude=tuple(args.exclude or ()),
                          default_excludes=not args.no_default_excludes)
        else:
            parser.error("either --root or --map is required")
        inventory = build_inventory(scope, collect_files(scope))
    except CodeMapError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return EXIT_INPUT_ERROR
    print_summary(inventory, scope.default_excludes)
    if args.out:
        prepare_output(args.out).write_text(json.dumps(inventory, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"Full list saved: {args.out}")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
