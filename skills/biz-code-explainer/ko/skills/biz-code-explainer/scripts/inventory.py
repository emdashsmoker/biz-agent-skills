#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Em Dash Smoker
"""분석 범위의 코드 목록을 만든다.

코드 지도를 쓰기 전에 범위의 크기와 구성 단위를 파악하는 용도이다.
Python 파일은 표준 라이브러리 ast 로 정의 목록을 함께 추출한다.

사용법:
  python inventory.py --root <폴더> [--include GLOB ...] [--exclude GLOB ...] [--out inventory.json]
  python inventory.py --map <코드 지도.json> [--out inventory.json]
결과: stdout 에 요약, --out 파일에 전체 목록(JSON)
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

sys.dont_write_bytecode = True   # 스킬 폴더에 실행 부산물을 남기지 않는다.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from codemap_core import (ASSIGNED_FUNCTION_LANGUAGES, DEFAULT_EXCLUDED_DIRS, KEYWORD_DEFINITIONS, KEYWORD_TYPE_DEFINITIONS,  # noqa: E402
                          SHAPE_LANGUAGES,
                          type_name_at, definition_name_at,
                          CodeMapError, DEFAULT_INCLUDE, Scope, ScopeFiles, tolerant_output,
                          SourceFile, collect_files, load_map, prepare_output, scope_from_map)

SUMMARY_LARGEST_FILES = 15
EXIT_OK, EXIT_INPUT_ERROR = 0, 2


def python_definitions(source: SourceFile) -> List[Dict[str, object]]:
    """Python 파일의 클래스와 함수 정의를 줄 범위와 함께 돌려준다.

    대조는 정의 이름으로 적은 위치마다 이 목록을 찾는다. 파일마다 한 번만 구문 분석하도록 결과를 보관한다.
    """
    cached = source.cache.get("python_definitions")
    if cached is None:
        cached = source.cache["python_definitions"] = _parse_python_definitions(source)
    return cached


def _parse_python_definitions(source: SourceFile) -> List[Dict[str, object]]:
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")   # 분석 대상 코드의 구문 경고는 범위 조사의 출력이 아니다.
            tree = ast.parse("\n".join(source.lines))
    except (SyntaxError, ValueError, RecursionError) as error:
        # 분석 대상이 실행 중인 Python 보다 새 문법을 쓰면 구문 분석이 실패한다. 원인을 남겨 대조와 코드 목록이 알리게 한다.
        version = ".".join(str(part) for part in sys.version_info[:2])
        line = getattr(error, "lineno", None)
        source.cache["python_parse_error"] = f"실행 중인 Python {version} 이 이 파일의 구문을 읽지 못함" + (f" ({line}줄)" if line else "")
        return []
    found: List[Dict[str, object]] = []

    def visit(node: ast.AST, prefix: str) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                qualname = f"{prefix}{child.name}"
                # 데코레이터는 정의의 일부이므로 시작 줄에 포함한다.
                start = min([child.lineno] + [d.lineno for d in child.decorator_list])
                kind = "class" if isinstance(child, ast.ClassDef) else "function"
                found.append({"kind": kind, "name": qualname,
                              "start": start, "end": child.end_lineno})
                visit(child, qualname + ".")
            elif isinstance(child, (ast.stmt, ast.excepthandler)) or type(child).__name__ == "match_case":
                visit(child, prefix)   # 조건문, 예외 처리 구문 안에 둔 정의도 같은 이름 공간에 속한다.

    visit(tree, "")
    return found


def outline_definitions(source: SourceFile) -> List[Dict[str, object]]:
    """Python 밖의 언어에서 정의의 이름과 시작 줄을 어림으로 돌려준다.

    구문 분석 없이 줄의 모양만 보므로 끝 줄은 담지 않는다. 큰 파일에서 읽을 위치를 찾는 용도이다.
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
            # 어셈블리의 레이블은 함수와 자료 표를 함께 가리키므로 종류를 label 로 적는다.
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
                entry["definitions_note"] = source.cache["python_parse_error"] + ". 코드 위치는 lines 와 symbol 로 기재"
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
    print(f"범위 루트: {inventory['root']}")
    print(f"파일 {totals['files']}개, 전체 {totals['lines']}줄, 대상 줄(공백 제외) {totals['target_lines']}줄")
    print(f"범위 지문: {inventory['digest'][:12]}")
    by_language: Counter = Counter()
    by_top_dir: Counter = Counter()
    for entry in inventory["files"]:
        by_language[entry["language"]] += entry["target_lines"]
        top = entry["path"].split("/")[0] if "/" in entry["path"] else "(루트)"
        by_top_dir[top] += entry["target_lines"]
    print("언어별 대상 줄: " + ", ".join(f"{k} {v}" for k, v in by_language.most_common()))
    print("최상위 폴더별 대상 줄: " + ", ".join(f"{k} {v}" for k, v in by_top_dir.most_common()))
    largest = sorted(inventory["files"], key=lambda f: -f["target_lines"])[:SUMMARY_LARGEST_FILES]
    print(f"대상 줄이 많은 파일 상위 {len(largest)}개:")
    for entry in largest:
        definitions = entry.get("definitions")
        suffix = f", 정의 {len(definitions)}개" if definitions is not None else ""
        print(f"  {entry['path']} (대상 {entry['target_lines']}줄, 전체 {entry['lines']}줄{suffix})")
    # 기본 제외가 켜져 있으면 기본 제외 폴더를 가리키는 패턴은 문법이 아닌 기본 제외 때문에 비므로 따로 알린다.
    # 기본 제외를 끈 범위에서는 그 폴더도 대조되므로 다른 패턴과 같은 원인으로 안내한다.
    default_dir_patterns = [p for p in inventory["unmatched_patterns"] if default_excludes
                            and any(part in DEFAULT_EXCLUDED_DIRS for part in re.split(r"[\\/]", p))]
    if default_dir_patterns:
        # 범위를 --root 로 주면 명령줄 옵션으로, --map 으로 주면 지도의 scope 로 해제하므로 두 방법을 함께 적는다.
        print("기본 제외 폴더를 가리켜 해당 파일이 없는 패턴: " + ", ".join(default_dir_patterns)
              + " (이 폴더는 지정하지 않아도 제외됨. 포함하려면 --no-default-excludes 또는 scope 의 \"default_excludes\": false 를 지정)")
    other_patterns = [p for p in inventory["unmatched_patterns"] if p not in default_dir_patterns]
    if other_patterns:
        print("해당하는 파일이 없는 범위 패턴: " + ", ".join(other_patterns)
              + " ('*' 는 폴더 경계를 넘지 않음. 하위 폴더까지 포함하려면 '**/' 를 앞에 붙임."
              + " 대괄호는 문자 그대로 대조하므로 '*.[ch]' 는 '*.c' 와 '*.h' 로 나누어 지정)")
    if inventory.get("default_excluded"):
        listed = ", ".join(f"{item['path']} (코드 파일 {item['code_files']}개)" for item in inventory["default_excluded"][:10])
        print(f"기본 제외 폴더 가운데 코드 파일이 있는 폴더 {len(inventory['default_excluded'])}곳: {listed}"
              " (빌드 산출물이 아닌 소스 폴더이면 --no-default-excludes 또는 scope 의 \"default_excludes\": false 로 포함)")
    if inventory["skipped"]:
        print(f"읽지 않은 파일 {len(inventory['skipped'])}개 (전체 목록은 --out 파일의 skipped)")
    unparsed = [entry for entry in inventory["files"] if entry.get("definitions_note")]
    if unparsed:
        listed = ", ".join(entry["path"] for entry in unparsed[:5]) + (" 등" if len(unparsed) > 5 else "")
        print(f"정의 목록을 만들지 못한 Python 파일 {len(unparsed)}개: {listed} ({unparsed[0]['definitions_note']})")


def main() -> int:
    tolerant_output()
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--root", help="분석 범위의 루트 폴더")
    parser.add_argument("--include", action="append", help="포함할 경로 glob (반복 지정 가능)")
    parser.add_argument("--exclude", action="append", help="제외할 경로 glob (반복 지정 가능)")
    parser.add_argument("--no-default-excludes", action="store_true",
                        help="build, dist, target 같은 기본 제외 폴더도 범위에 넣음 (--root 와 함께 사용)")
    parser.add_argument("--map", help="scope 를 읽을 코드 지도 파일 (--root 대신 사용)")
    parser.add_argument("--out", help="전체 목록을 저장할 JSON 파일 경로")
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
            parser.error("--root 또는 --map 중 하나가 필요함")
        inventory = build_inventory(scope, collect_files(scope))
    except CodeMapError as exc:
        print(f"오류: {exc}", file=sys.stderr)
        return EXIT_INPUT_ERROR
    print_summary(inventory, scope.default_excludes)
    if args.out:
        prepare_output(args.out).write_text(json.dumps(inventory, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"전체 목록 저장: {args.out}")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
