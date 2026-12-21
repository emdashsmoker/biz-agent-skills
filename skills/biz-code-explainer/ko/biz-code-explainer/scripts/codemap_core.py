#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Em Dash Smoker
"""biz-code-explainer 공통 모듈.

분석 범위의 파일 열거, 줄 분류, 코드 지도 읽기를 한곳에서 정의한다.
코드 목록, 대조, 조판 스크립트가 같은 정의를 공유해야 세 결과가 서로 일치한다.
"""
from __future__ import annotations

import functools
import hashlib
import json
import os
import sys
import re
import signal
import stat
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

# 저장소에 흔히 함께 있는 도구 산출물 폴더. 분석 대상이 이 이름의 폴더에 있으면
# scope.default_excludes 를 false 로 두어 해제한다.
DEFAULT_EXCLUDED_DIRS = (
    ".git", ".hg", ".svn", "node_modules", "__pycache__", ".venv", "venv",
    "target", "dist", "build", ".mypy_cache", ".pytest_cache", ".tox",
    ".idea", ".vscode",
)
# 기본 제외 폴더 가운데 소스 폴더의 이름으로도 쓰이는 이름. 코드 파일이 있으면 범위를 정할 때 알린다.
AMBIGUOUS_EXCLUDED_DIRS = ("target", "dist", "build")
EXCLUDED_DIR_FILE_LIMIT = 1000
# 한국어 저장소의 오래된 파일은 cp949 인 경우가 있어 utf-8 다음 순서로 시도한다.
# 마지막의 latin-1 은 어느 바이트든 읽는다. 오래된 소스에 섞인 낱개의 비표준 바이트 때문에 파일 전체를 버리지 않기 위함이다.
TEXT_ENCODINGS = ("utf-8-sig", "cp949", "latin-1")
MAX_FILE_BYTES = 2 * 1024 * 1024
DEFAULT_INCLUDE = ("**/*",)

LANGUAGE_BY_SUFFIX = {
    ".py": "Python", ".rs": "Rust", ".js": "JavaScript", ".jsx": "JavaScript",
    ".ts": "TypeScript", ".tsx": "TypeScript", ".java": "Java", ".kt": "Kotlin",
    ".go": "Go", ".c": "C", ".h": "C/C++ 헤더", ".s": "Assembly", ".asm": "Assembly", ".agc": "Assembly", ".cpp": "C++", ".cc": "C++", ".cxx": "C++",
    ".hpp": "C++", ".hh": "C++", ".hxx": "C++", ".inl": "C++", ".m": "Objective-C", ".mm": "Objective-C",
    ".pc": "Pro*C",
    ".cs": "C#", ".rb": "Ruby", ".php": "PHP", ".swift": "Swift",
    ".scala": "Scala", ".sql": "SQL", ".pks": "SQL", ".pkb": "SQL", ".pls": "SQL", ".plsql": "SQL", ".sh": "Shell", ".bash": "Shell", ".zsh": "Shell", ".r": "R",
    ".ps1": "PowerShell", ".psm1": "PowerShell", ".bat": "Batch", ".cmd": "Batch",
    ".kts": "Kotlin", ".mjs": "JavaScript", ".cjs": "JavaScript", ".vue": "Vue", ".dart": "Dart", ".jsp": "JSP",
}


# 콜론 없이 줄 맨 앞에 적는 레이블 (DASM, MASM, AGC 등). 지시문과 상수 정의는 코드의 위치가 아니므로 뺀다.
ASSEMBLY_COLUMN_LABEL = re.compile(r"^([A-Za-z0-9_@$?][^\s;#:,()=]*)\s+(\S+)")
ASSEMBLY_NOT_LABELS = frozenset(
    "assume public extrn extern include title page subttl name end if else endif ifdef ifndef org processor seg "
    "section segment global bits macro macro? endm align incbin incdir def redef for rept endr assert static_assert "
    "export purge print println fail warn opt charmap newcharmap setcharmap load endl union nextu endu endc elif shift".split())
# 둘째 낱말이 상수 정의이거나 구획을 여닫는 지시문이면 첫 낱말은 코드의 위치가 아니다.
ASSEMBLY_CONSTANT_WORDS = frozenset({"=", "==", "equ", "set", "equals", "segment", "ends", "endp", "group", "struc"})
ASSEMBLY_COMMENT_STARTS = (";", "#", "*", "//")
PRO_C_SUFFIX = ".pc"
EMBEDDED_SQL = re.compile(r"\bEXEC\s+SQL\b", re.IGNORECASE)
# 레이블 뒤에는 명령이나 지시문의 낱말이 온다. 둘째 낱말이 숫자나 문자열이면 첫 낱말은 인자를 받는 지시문이나 명령이다.
ASSEMBLY_LITERAL = re.compile(r"""["'<]|[-+]?(?:\d+|0x[0-9a-f]+|\d[0-9a-f]*h|\$[0-9a-f]+|%[01]+),?$""", re.IGNORECASE)


def _assembly_column_label(source: "SourceFile", line: str) -> Optional[str]:
    """줄 맨 앞의 낱말이 레이블이면 그 이름을 돌려준다. 명령을 들여 쓰는 파일에서만 맨 앞 낱말을 레이블로 본다."""
    found = ASSEMBLY_COLUMN_LABEL.match(line)
    if not found or not re.search(r"[A-Za-z]", found.group(1)):
        return None
    if found.group(1).lower() in ASSEMBLY_NOT_LABELS or found.group(2).lower() in ASSEMBLY_CONSTANT_WORDS \
            or ASSEMBLY_LITERAL.match(found.group(2)):
        return None
    indented = source.cache.get("indented_code")
    if indented is None:
        code = [text for text in source.lines if text.strip() and not text.lstrip().startswith(ASSEMBLY_COMMENT_STARTS)]
        indented = bool(code) and sum(1 for text in code if text[0] in " \t") * 2 >= len(code)
        source.cache["indented_code"] = indented   # 파일마다 한 번만 센다.
    return found.group(1) if indented else None


def _code_part(line: str) -> str:
    """줄 끝의 주석('//', '/*')을 뗀 앞부분을 돌려준다. 주석 속 'type(...)' 같은 낱말이 정의로 잡히지 않게 한다.

    따옴표 안의 '//'(주소 문자열 등)는 주석이 아니므로 따옴표 수가 짝수인 위치에서만 자른다.
    """
    # 앞부분의 따옴표 수는 이어서 센다. 표지마다 줄 처음부터 다시 세면 표지가 많은 긴 줄에서 시간이 길이의 제곱으로 늘어난다.
    double_quotes = single_quotes = counted = 0
    for found in re.finditer(r"//|/\*", line):
        double_quotes += line.count('"', counted, found.start())
        single_quotes += line.count("'", counted, found.start())
        counted = found.start()
        if double_quotes % 2 == 0 and single_quotes % 2 == 0:
            return line[:counted]
    return line


# 관계 후보는 코드의 식별자에서 찾는다. 주석 속 낱말은 호출이나 참조가 아니므로 언어별 주석 표지로 떼어 낸다.
SLASH_COMMENT_LANGUAGES = frozenset({"C", "C++", "C/C++ 헤더", "C#", "Java", "JavaScript", "TypeScript", "Go", "Rust",
                                     "Swift", "Kotlin", "Dart", "Scala", "PHP", "Objective-C", "Pro*C", "Vue"})
LINE_COMMENT_MARKERS = {"Python": "#", "Shell": "#", "Ruby": "#", "PowerShell": "#", "R": "#", "SQL": "--",
                        "Assembly": ";", "Perl": "#"}
# 언어 표에 없는 형식 가운데 '#' 가 줄 주석인 설정과 빌드 형식. 언어 표기가 확장자 이름이라 확장자로 등록한다.
# '.pl' 은 Prolog 와 같이 쓰고 확장자 없는 파일에는 C 헤더도 있어 '#' 의 뜻이 갈리므로 등록하지 않는다.
HASH_COMMENT_SUFFIXES = frozenset({".pm", ".yml", ".yaml", ".toml", ".conf", ".cfg", ".properties", ".cmake", ".mk",
                                   ".tf"})
HASH_COMMENT_FILE_NAMES = frozenset({"makefile", "gnumakefile", "dockerfile", "cmakelists.txt"})


def _cut_marker(line: str, marker: str) -> str:
    """따옴표 밖에 있는 주석 표지 앞부분을 돌려준다. '#' 표지는 셸의 '$#' 같은 쓰임과 구분하려고 공백 뒤에서만 자른다."""
    start = 0
    double_quotes = single_quotes = 0
    while True:
        index = line.find(marker, start)
        if index < 0:
            return line
        # 앞부분의 따옴표 수는 이어서 센다. 표지마다 줄 처음부터 다시 세면 표지가 많은 긴 줄에서 시간이 길이의 제곱으로 늘어난다.
        double_quotes += line.count('"', start, index)
        single_quotes += line.count("'", start, index)
        outside = double_quotes % 2 == 0 and single_quotes % 2 == 0
        if outside and (marker != "#" or index == 0 or line[index - 1].isspace()):
            return line[:index]
        start = index + len(marker)


def code_only(source: "SourceFile", line: str) -> str:
    """줄에서 주석을 뺀 코드 부분을 돌려준다. 주석 표지를 모르는 언어와 형식은 줄을 그대로 돌려준다."""
    stripped = line.lstrip()
    if source.language == "Assembly" and stripped.startswith(ASSEMBLY_COMMENT_STARTS):
        return ""
    if source.language in SLASH_COMMENT_LANGUAGES:
        return "" if stripped.startswith(("//", "/*", "*")) else _code_part(line)
    marker = LINE_COMMENT_MARKERS.get(source.language) or _hash_comment_marker(source.path)
    return _cut_marker(line, marker) if marker else line


def _hash_comment_marker(path: str) -> Optional[str]:
    """언어 표에 없는 설정과 빌드 형식 가운데 '#' 가 줄 주석인 파일이면 '#' 를 돌려준다."""
    name = Path(untagged_name(path)).name.lower()
    return "#" if name in HASH_COMMENT_FILE_NAMES or Path(name).suffix in HASH_COMMENT_SUFFIXES else None


def definition_name_at(source: "SourceFile", line_no: int) -> Optional[str]:
    """그 줄에서 시작하는 함수 정의나 함수형 매크로의 이름을 어림으로 돌려준다 (Python 밖의 언어).

    구문 분석 없이 줄의 모양만 본다. 정의에 예약어를 쓰는 언어는 예약어가 있는 줄을 정의로 본다.
    그 밖의 언어는 이름 뒤에 여는 괄호가 오고 세미콜론보다 여는 중괄호가 먼저 나오면 정의로 본다.
    선언(세미콜론으로 끝남)과 조건문은 걸러진다. 참고용이므로 놓치는 정의가 있을 수 있다.
    """
    line = source.lines[line_no - 1]
    keyword = KEYWORD_DEFINITIONS.get(source.language)
    assigned = source.language in ASSIGNED_FUNCTION_LANGUAGES
    direct = MACRO_DEFINITION.match(line) or (assigned and ASSIGNED_FUNCTION.match(line)) \
        or (keyword and keyword.search(line))
    if direct:
        return next(group for group in direct.groups() if group)
    if source.language == "Assembly":
        return _assembly_column_label(source, line)
    method = METHOD_DEFINITION.match(line) if assigned else None
    if method and method.group(1) not in NOT_DEFINITION_NAMES:
        return method.group(1)
    if keyword:
        return None   # 예약어로 정의를 찾는 언어는 줄의 모양으로 어림하지 않는다.
    found = FIRST_PAREN_NAME.match(_code_part(line))
    if not found or found.group(1) in NOT_DEFINITION_NAMES:
        return None
    if re.search(r"(?<![A-Za-z0-9_])(new|throw|return|await)\s+$", line[:found.start(1)]):
        return None   # 객체 생성과 호출 문장은 정의가 아니다.
    if line.lstrip().startswith(("//", "/*", "*")):
        return None   # 주석 줄의 낱말은 정의가 아니다.
    if line.count(")") > line.count("("):
        return None   # 닫는 괄호가 더 많은 줄은 앞줄에서 이어진 식이다 (여러 줄 조건문 안의 호출).
    following = " ".join(source.lines[line_no - 1:line_no - 1 + DEFINITION_LOOKAHEAD])[found.end():]
    brace, semicolon = following.find("{"), following.find(";")
    return found.group(1) if brace != -1 and (semicolon == -1 or brace < semicolon) else None


def tolerant_output() -> None:
    """콘솔의 문자 집합에 없는 글자가 출력을 중단시키지 않게 한다.

    콘솔의 인코딩은 운영체제와 실행 환경마다 다르다(예: 한국어 Windows 의 cp949). 지도의 문장이나
    파일 경로에 그 인코딩에 없는 글자가 있어도 결과가 끝까지 출력되도록 해당 글자만 이스케이프로 바꾼다.
    """
    # 출력을 head 같은 명령으로 넘기다 상대가 먼저 닫아도 오류 문구 없이 끝나게 한다 (해당 신호가 있는 운영체제).
    sigpipe = getattr(signal, "SIGPIPE", None)
    if sigpipe is not None:
        signal.signal(sigpipe, signal.SIG_DFL)
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(errors="backslashreplace")


# 확장자가 없는 실행 스크립트는 첫 줄의 실행기 지정(#!)으로 언어를 정한다.
LANGUAGE_BY_INTERPRETER = (
    ("python", "Python"), ("bash", "Shell"), ("zsh", "Shell"), ("ksh", "Shell"), ("dash", "Shell"), ("sh", "Shell"),
    ("perl", "Perl"), ("ruby", "Ruby"), ("node", "JavaScript"), ("pwsh", "PowerShell"), ("php", "PHP"),
)


# 함수 정의에 예약어를 쓰는 언어는 그 예약어로 정의를 찾는다. 이름 뒤에 블록이 오는 호출식
# (Kotlin 의 Column(...) { }, 콜백 호출 등)을 정의로 오인하지 않기 위해서이다.
_NAME = r"([A-Za-z_][A-Za-z0-9_]*)"
# 정규식은 긴 줄에서도 시간이 줄 길이에 비례하도록 쓴다. 분석 대상의 파일은 한 줄이 수십만 자일 수 있다.
# 같은 공백을 이웃한 두 항이 나누어 받게 쓰거나 줄 끝까지 훑는 항을 낱말마다 다시 시작하게 쓰면 시간이 길이의 제곱으로 늘어난다.
KOTLIN_TYPE_MAX_CHARS = 200   # Kotlin 함수 이름 앞의 형식 인자('<T>')와 수신 형식('Map<String, Int>.')으로 볼 최대 길이
KEYWORD_DEFINITIONS = {
    "Kotlin": re.compile(r"(?<![A-Za-z0-9_])fun\s+(?:<[^>]{0,%d}>\s*)?(?:[A-Za-z_][A-Za-z0-9_<>?, ]{0,%d}\.)?"
                         % (KOTLIN_TYPE_MAX_CHARS, KOTLIN_TYPE_MAX_CHARS) + _NAME + r"\s*\("),
    "Swift": re.compile(r"(?<![A-Za-z0-9_])func\s+" + _NAME + r"\s*[(<]"),
    "Rust": re.compile(r"(?<![A-Za-z0-9_])fn\s+" + _NAME + r"\s*[(<]"),
    "Go": re.compile(r"^func\s+(?:\([^)]*\)\s*)?" + _NAME + r"\s*[(\[]"),
    "PHP": re.compile(r"(?<![A-Za-z0-9_])function\s+&?" + _NAME + r"\s*\("),
    "Scala": re.compile(r"(?<![A-Za-z0-9_])def\s+" + _NAME),
    "Ruby": re.compile(r"^\s*def\s+(?:self\.)?([A-Za-z_][A-Za-z0-9_]*[?!=]?)"),
    "JavaScript": re.compile(r"(?<![A-Za-z0-9_$])function(?:\s*\*\s*|\s+)" + _NAME + r"\s*[(<]"),
    "TypeScript": re.compile(r"(?<![A-Za-z0-9_$])function(?:\s*\*\s*|\s+)" + _NAME + r"\s*[(<]"),
    "PowerShell": re.compile(r"^\s*(?:function|filter)\s+(?:[A-Za-z]+:)?([A-Za-z_][A-Za-z0-9_-]*)", re.IGNORECASE),
    # SQL 은 프로시저, 함수, 트리거, 뷰, 테이블, 패키지를 만드는 문장의 이름을 정의로 본다.
    "SQL": re.compile(r"^\s*create\s+(?:or\s+replace\s+)?(?:definer\s*=\s*\S+\s+)?(?:temp(?:orary)?\s+)?"
                      r"(?:procedure|function|trigger|view|materialized\s+view|table|package(?:\s+body)?)\s+"
                      r"(?:if\s+not\s+exists\s+)?(?:[`\"\[]?[\w$]+[`\"\]]?\.)?[`\"\[]?([A-Za-z_][\w$]*)", re.IGNORECASE),
    "Shell": re.compile(r"^\s*(?:function\s+([A-Za-z_][A-Za-z0-9_-]*)|([A-Za-z_][A-Za-z0-9_-]*)\s*\(\s*\))"),
    # 어셈블리는 줄 맨 앞의 레이블, 프로시저 선언, 매크로 선언을 정의로 본다. 점이나 숫자로 시작하는 지역 레이블은 담지 않는다.
    "Assembly": re.compile(r"^([A-Za-z_@$?][A-Za-z0-9_@$?.]*)::?(?!\S)"
                           r"|^\s*([A-Za-z_@$?][A-Za-z0-9_@$?]*)\s+(?:proc|macro)\b"
                           r"|^\s*[.%]?macro\??\s+([A-Za-z_@$?][A-Za-z0-9_@$?]*)", re.IGNORECASE),
}
# 예약어로 형식을 선언하는 언어의 형식 정의. 큰 파일에서 읽을 위치를 찾는 용도이며 묶음 선언은 담지 않는다.
KEYWORD_TYPE_DEFINITIONS = {
    "Go": re.compile(r"^type\s+" + _NAME + r"\b"),
    "Rust": re.compile(r"^\s*(?:pub(?:\([^)]*\))?\s+)?(?:struct|enum|trait|union)\s+" + _NAME + r"\b"),
}
ASSIGNED_FUNCTION_LANGUAGES = frozenset({"JavaScript", "TypeScript", "Vue"})
# 클래스나 객체 안의 메서드 정의 ('  async send(message) {'). 호출 문장은 여는 중괄호로 끝나지 않는다.
METHOD_DEFINITION = re.compile(
    r"^\s+(?:(?:public|private|protected|static|async|override|readonly|get|set)\s+)*(?:\*\s*)?([A-Za-z_$#][A-Za-z0-9_$]*)\s*"
    r"(?:<[^>()]*>)?\([^()]*\)\s*(?::[^={]+)?\{\s*$")
ASSIGNED_FUNCTION = re.compile(
    r"\s*(?:export\s+)?(?:default\s+)?(?:const|let|var)\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*(?::[^=]*)?=\s*"
    r"(?:async\s*)?(?:function\b|\([^()]*\)\s*(?::[^=]*)?=>|\(\s*$|[A-Za-z_$][A-Za-z0-9_$]*\s*=>)")


# 어노테이션(@Module(...))과 멤버 호출(a.b(), a->b())의 이름은 정의가 아니다.
FIRST_PAREN_NAME = re.compile(r"[^(]*?(?<![A-Za-z0-9_.>@])([A-Za-z_][A-Za-z0-9_]*)\s*\(")
MACRO_DEFINITION = re.compile(r"\s*#\s*define\s+([A-Za-z_][A-Za-z0-9_]*)\(")
NOT_DEFINITION_NAMES = frozenset(
    "if for while switch return sizeof catch defined else do new delete throw typeof assert case try synchronized using lock "
    "void int char long short unsigned signed float double bool static struct union enum const "
    "__attribute__ __declspec".split())   # 컴파일러 속성 표기는 괄호가 붙어도 정의가 아니다.
DEFINITION_LOOKAHEAD = 6
# 줄의 모양으로 함수 정의를 어림하는 언어. 코드 목록에 정의 위치를 싣는 대상이다.
SHAPE_LANGUAGES = frozenset({"C", "C++", "C/C++ 헤더", "Java", "C#", "Objective-C", "Pro*C", "Dart"})
TYPE_DEFINITION = re.compile(r"^\s*(?:(?:public|private|protected|internal|static|final|abstract|sealed|partial|export|default)\s+)*"
                             r"(?:enum\s+(?:class|struct)|class|interface|enum|record|struct)\s+([A-Za-z_][A-Za-z0-9_]*)")
# 형식 이름 뒤에 함수 이름과 괄호가 오면 그 형식을 돌려주는 함수이다 (struct foo *bar(...)).
TYPE_RETURNING_FUNCTION = re.compile(r"[*&\s]*[A-Za-z_][A-Za-z0-9_]*\s*\(")


def _without_trailing_comment(text: str) -> str:
    """줄 끝의 공백과 주석('//' 주석, 줄 끝에서 닫히는 '/* */' 주석)을 뗀다.

    정규식으로 떼면 공백이나 '/*' 가 길게 이어진 줄에서 시간이 줄 길이의 제곱으로 늘어나므로 위치를 직접 찾는다.
    """
    stripped = text.rstrip()
    cut = len(stripped)
    line_comment = text.find("//")
    if line_comment != -1:
        cut = min(cut, line_comment)
    if stripped.endswith("*/"):
        block_comment = text.find("/*", 0, len(stripped) - 2)
        if block_comment != -1:
            cut = min(cut, block_comment)
    return text[:cut].rstrip()


def type_name_at(line: str) -> Optional[str]:
    """그 줄에서 시작하는 형식 정의(class, struct, enum 등)의 이름을 어림으로 돌려준다.

    변수 선언과 미리 선언한 형식(struct stat buf; struct stat;), 초기값을 주는 변수(struct a b = {),
    형식을 돌려주는 함수는 형식 정의가 아니다.
    """
    found = TYPE_DEFINITION.match(line)
    if not found:
        return None
    rest = line[found.end():]
    before_brace = rest.split("{")[0]
    if TYPE_RETURNING_FUNCTION.match(rest) or "=" in before_brace:
        return None
    if rest.strip() and not rest.strip().strip("*&"):
        return None   # 'struct cpu*' 처럼 포인터 표기만 남은 줄은 다음 줄에 오는 함수의 반환 형식이다.
    if "{" not in rest and _without_trailing_comment(rest).endswith(";"):
        return None
    return found.group(1)


class CodeMapError(Exception):
    """사용자가 입력이나 코드 지도를 고쳐서 해결할 수 있는 오류."""


def untagged_name(path: str) -> str:
    """경로의 파일 이름에서 '#' 뒤의 꼬리표를 뗀다 ('x.conf#패키지이름' 은 'x.conf').

    꼬리표는 파일 이름에 붙는 표기이므로 폴더 이름의 '#' 는 그대로 둔다.
    """
    name = Path(path).name
    return name.split("#")[0] or name


def _interpreter_name(first_line: str) -> str:
    """실행기 지정 줄('#!/usr/bin/env python3')에서 실행기의 이름을 돌려준다.

    '/usr/share/...' 같은 폴더 이름이 실행기 이름으로 읽히지 않게 경로의 마지막 마디만 본다.
    env 를 거치는 줄은 옵션과 변수 대입을 건너뛴 다음 낱말이 실행기이다.
    """
    words = [Path(word).name for word in first_line[2:].split() if not word.startswith("-") and "=" not in word]
    if words and words[0] == "env":
        words = words[1:]
    return words[0] if words else ""


@dataclass
class SourceFile:
    path: str            # 범위 루트 기준 POSIX 상대 경로
    lines: List[str]
    sha256: str
    encoding: str
    # 파일마다 한 번만 구하면 되는 분석 결과(정의 목록 등)를 담아 둔다. 같은 파일의 위치마다 다시 구하지 않기 위함이다.
    cache: Dict[str, object] = field(default_factory=dict, repr=False, compare=False)

    def _has_embedded_sql(self) -> bool:
        """'.pc' 는 pkg-config 파일의 확장자이기도 하므로 내장 SQL 표기가 있는 파일만 Pro*C 로 본다."""
        found = self.cache.get("embedded_sql")
        if found is None:
            found = self.cache["embedded_sql"] = any(EMBEDDED_SQL.search(line) for line in self.lines)
        return found

    @property
    def language(self) -> str:
        # 'x.conf#패키지이름' 처럼 확장자 뒤에 꼬리표가 붙은 파일 이름은 꼬리표를 떼고 본다.
        suffix = Path(untagged_name(self.path)).suffix.lower()
        if suffix in LANGUAGE_BY_SUFFIX and not (suffix == PRO_C_SUFFIX and not self._has_embedded_sql()):
            return LANGUAGE_BY_SUFFIX[suffix]
        first_line = self.lines[0] if self.lines else ""
        if first_line.startswith("#!"):
            name = _interpreter_name(first_line)
            for interpreter, language in LANGUAGE_BY_INTERPRETER:
                if name.startswith(interpreter):
                    return language
        return suffix.lstrip(".") or "기타"

    def is_target(self, line_no: int) -> bool:
        """대상 줄 여부. 공백이 아닌 줄을 대상 줄로 정의한다.

        주석 문법은 언어마다 달라 주석 줄을 따로 가리지 않는다. 이 정의는
        모든 언어에 같은 방식으로 적용된다.
        """
        # 빈 파일의 파일 전체 위치처럼 범위를 벗어난 줄 번호는 대상 줄이 아니다.
        return 0 < line_no <= len(self.lines) and bool(self.lines[line_no - 1].strip())

    def target_line_numbers(self) -> List[int]:
        return [n for n in range(1, len(self.lines) + 1) if self.is_target(n)]

    def text_of(self, start: int, end: int) -> str:
        return "\n".join(self.lines[start - 1:end])


@dataclass
class Scope:
    root: Path
    include: Tuple[str, ...] = DEFAULT_INCLUDE
    exclude: Tuple[str, ...] = ()
    default_excludes: bool = True


@dataclass
class ScopeFiles:
    files: Dict[str, SourceFile] = field(default_factory=dict)
    skipped: List[Dict[str, str]] = field(default_factory=list)
    unmatched_patterns: List[str] = field(default_factory=list)   # 해당하는 파일이 없는 범위 패턴
    default_excluded: List[Dict[str, object]] = field(default_factory=list)   # 코드 파일이 있는 기본 제외 폴더

    @property
    def digest(self) -> str:
        """범위 전체의 지문. 도식이 어느 시점의 코드와 대조되었는지 식별한다."""
        hasher = hashlib.sha256()
        for path in sorted(self.files):
            hasher.update(f"{path}\0{self.files[path].sha256}\n".encode("utf-8"))
        return hasher.hexdigest()


@functools.lru_cache(maxsize=None)
def glob_to_regex(pattern: str) -> "re.Pattern[str]":
    """'**' 를 지원하는 glob 을 정규식으로 바꾼다.

    pathlib 의 전체 경로 glob 대조는 최신 Python 에만 있어 직접 변환한다.
    범위의 파일마다 같은 패턴을 대조하므로 변환 결과를 보관하여 다시 쓴다.
    """
    out: List[str] = []
    i = 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif pattern[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pattern[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    return re.compile("".join(out) + r"\Z")


def matches_any(path: str, patterns: Iterable[str]) -> bool:
    return any(glob_to_regex(p).match(path) for p in patterns)


LINE_BREAK = re.compile(r"\r\n|\n|\r")
READ_FAIL_BINARY = "텍스트로 읽을 수 없음 (NUL 문자가 있어 이진 파일로 판단)"
READ_FAIL_ENCODING = "텍스트로 읽을 수 없음 (지원하는 문자 인코딩으로 해석되지 않음)"
READ_FAIL_SPECIAL = "일반 파일이 아님 (파이프, 소켓, 장치 파일 등)"
READ_FAIL_SYSTEM = "운영체제가 읽기를 거부함"


def split_lines(text: str) -> List[str]:
    """편집기와 같은 기준(LF, CRLF, CR)으로 줄을 나눈다.

    str.splitlines 는 쪽 나눔 문자 같은 다른 제어 문자에서도 줄을 나누어 편집기의 줄 번호와 어긋난다.
    """
    lines = LINE_BREAK.split(text)
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def _read_text(file_path: Path) -> Tuple[Optional[Tuple[str, str]], str]:
    """파일을 텍스트로 읽는다. 읽지 못하면 사유를 함께 돌려준다."""
    # 오래된 소스 파일은 파일 끝을 NUL 과 파일 끝 표시 문자로 채운다. 첫 NUL 뒤에 채움 문자만 있으면 내용이 아니므로 뗀다.
    raw = file_path.read_bytes()
    first_nul = raw.find(b"\0")
    if first_nul != -1 and not raw[first_nul:].strip(b"\x00\x1a\r\n\t "):
        raw = raw[:first_nul]
    raw = raw.rstrip(b"\x1a")
    if b"\0" in raw:
        return None, READ_FAIL_BINARY
    for encoding in TEXT_ENCODINGS:
        try:
            return (raw.decode(encoding), encoding), ""
        except UnicodeDecodeError:
            continue
    return None, READ_FAIL_ENCODING


def _count_code_files(folder: Path, scope: Scope) -> int:
    """기본 제외 폴더 안에서 범위 패턴에 해당하는 코드 파일의 수를 센다 (상한까지만)."""
    count = 0
    for dir_path, _dir_names, file_names in os.walk(folder):
        for name in file_names:
            rel = (Path(dir_path) / name).relative_to(scope.root).as_posix()
            if (Path(name).suffix.lower() in LANGUAGE_BY_SUFFIX and matches_any(rel, scope.include)
                    and not matches_any(rel, scope.exclude)):
                count += 1
                if count >= EXCLUDED_DIR_FILE_LIMIT:
                    return count
    return count


def _may_hold_scope_files(folder: str, scope: Scope) -> bool:
    """폴더 아래에 범위의 파일이 있을 수 있는지 include 패턴에서 와일드카드 앞의 고정된 부분으로 어림한다."""
    prefix = folder + "/"
    if matches_any(folder, scope.exclude) or matches_any(prefix + "_", scope.exclude):
        return False
    fixed_parts = [re.split(r"[*?]", pattern, 1)[0] for pattern in scope.include]
    return any(prefix.startswith(fixed) or fixed.startswith(prefix) for fixed in fixed_parts)


def collect_files(scope: Scope) -> ScopeFiles:
    """범위에 속한 텍스트 파일을 읽는다. 읽지 못한 파일은 사유와 함께 남긴다."""
    if not scope.root.is_dir():
        raise CodeMapError(f"범위 루트 폴더가 없음: {scope.root}")
    result = ScopeFiles()
    # 패턴이 어느 파일에도 해당하지 않으면 범위가 의도와 다르게 정해진 것이므로 따로 알린다.
    patterns = {p: glob_to_regex(p) for p in (*scope.include, *scope.exclude)}
    matched = set()
    for dir_path, dir_names, file_names in os.walk(scope.root):
        if scope.default_excludes:
            for name in sorted(set(dir_names) & set(AMBIGUOUS_EXCLUDED_DIRS)):
                folder = Path(dir_path) / name
                # 링크 폴더는 범위 루트 밖을 가리킬 수 있으므로 안의 파일을 세지 않는다.
                count = 0 if folder.is_symlink() else _count_code_files(folder, scope)
                if count:
                    result.default_excluded.append({"path": folder.relative_to(scope.root).as_posix(), "code_files": count})
            dir_names[:] = [d for d in dir_names if d not in DEFAULT_EXCLUDED_DIRS]
        dir_names.sort()
        for name in dir_names:
            folder = Path(dir_path) / name
            rel = folder.relative_to(scope.root).as_posix()
            # 링크 폴더는 따라가지 않는다. 폴더 하나가 알림 없이 범위에서 빠지지 않게 읽지 않은 항목으로 남긴다.
            if folder.is_symlink() and _may_hold_scope_files(rel, scope):
                result.skipped.append({"path": rel, "reason": f"심볼릭 링크 폴더 (대상 {os.readlink(folder)})"})
        for name in sorted(file_names):
            full = Path(dir_path) / name
            rel = full.relative_to(scope.root).as_posix()
            matched.update(p for p, regex in patterns.items() if regex.match(rel))
            if not matches_any(rel, scope.include) or matches_any(rel, scope.exclude):
                continue
            if full.is_symlink():
                # 링크는 저장소 밖의 파일을 가리킬 수 있고 같은 내용을 두 번 세게 하므로 따라가지 않는다.
                result.skipped.append({"path": rel, "reason": f"심볼릭 링크 (대상 {os.readlink(full)})"})
                continue
            try:
                status = full.stat()
                if not stat.S_ISREG(status.st_mode):
                    # 이름 붙은 파이프 같은 특수 파일은 읽기가 끝나지 않을 수 있다.
                    result.skipped.append({"path": rel, "reason": READ_FAIL_SPECIAL})
                    continue
                if status.st_size > MAX_FILE_BYTES:
                    result.skipped.append({"path": rel, "reason": "파일 크기 상한 초과"})
                    continue
                decoded, fail_reason = _read_text(full)
            except OSError as exc:
                # 권한이 없는 파일 하나 때문에 범위 전체의 조사가 중단되지 않게 사유를 남기고 넘어간다.
                result.skipped.append({"path": rel, "reason": f"{READ_FAIL_SYSTEM} ({exc.strerror})"})
                continue
            if decoded is None:
                result.skipped.append({"path": rel, "reason": fail_reason})
                continue
            text, encoding = decoded
            result.files[rel] = SourceFile(
                path=rel,
                lines=split_lines(text),
                sha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
                encoding=encoding,
            )
    result.unmatched_patterns = [p for p in patterns if p not in matched]
    return result


# scope 에서 문자열의 목록으로 적는 항목과 오류 문구에 보일 예
SCOPE_LIST_EXAMPLES = {"include": "src/**/*.py", "exclude": "**/test_*.py", "reviewed_conditions": "CONFIG_X86"}


def scope_from_map(map_data: dict, map_path: Path) -> Scope:
    """코드 지도의 scope 를 읽는다. 상대 루트는 지도 파일의 폴더를 기준으로 한다."""
    raw = map_data.get("scope")
    if not isinstance(raw, dict) or "root" not in raw:
        raise CodeMapError("코드 지도에 scope.root 가 필요함")
    if not isinstance(raw["root"], str):
        raise CodeMapError("scope.root 는 폴더 경로 문자열이어야 함")
    # 목록 자리에 문자열을 적으면 글자 하나하나가 항목으로 읽혀 범위와 참고 출력이 달라지므로 형을 먼저 확인한다.
    for key, example in SCOPE_LIST_EXAMPLES.items():
        value = raw.get(key)
        if value is not None and not (isinstance(value, list) and all(isinstance(item, str) for item in value)):
            raise CodeMapError(f"scope.{key} 는 문자열의 목록이어야 함 (예: [\"{example}\"])")
    root = Path(raw["root"])
    if not root.is_absolute():
        root = (map_path.parent / root).resolve()
    return Scope(
        root=root,
        include=tuple(raw.get("include") or DEFAULT_INCLUDE),
        exclude=tuple(raw.get("exclude") or ()),
        default_excludes=bool(raw.get("default_excludes", True)),
    )


def load_map(map_path: Path) -> dict:
    try:
        # Windows 의 편집기가 파일 앞에 붙이는 BOM 이 있어도 읽히도록 utf-8-sig 로 읽는다.
        data = json.loads(map_path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        raise CodeMapError(f"코드 지도 파일이 없음: {map_path}")
    except OSError as exc:
        raise CodeMapError(f"코드 지도 파일을 읽을 수 없음: {map_path} ({exc.strerror})")
    except UnicodeDecodeError:
        raise CodeMapError(f"코드 지도가 UTF-8 이 아님: {map_path} (UTF-8 로 다시 저장)")
    except json.JSONDecodeError as exc:
        raise CodeMapError(f"코드 지도 JSON 문법 오류: {exc}")
    if not isinstance(data, dict):
        raise CodeMapError("코드 지도의 최상위는 객체여야 함")
    return data


def prepare_output(path: str) -> Path:
    """결과 파일을 쓸 폴더가 없으면 만든다. 폴더가 없어 생기는 오류가 대조 미통과와 같은 종료 코드로 끝나지 않게 한다."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    return target


def merge_ranges(numbers: Iterable[int]) -> List[Tuple[int, int]]:
    """줄 번호를 정렬하여 연속 구간으로 합친다."""
    ranges: List[Tuple[int, int]] = []
    for n in sorted(numbers):
        if ranges and n == ranges[-1][1] + 1:
            ranges[-1] = (ranges[-1][0], n)
        else:
            ranges.append((n, n))
    return ranges
