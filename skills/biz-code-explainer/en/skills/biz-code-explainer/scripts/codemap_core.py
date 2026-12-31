#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Em Dash Smoker
"""Shared module of biz-code-explainer.

Defines file listing, line classification and code map loading for the analysis scope in one place.
The inventory, verification and rendering scripts must share these definitions for their results to agree.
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

# Tool output folders often found inside a repository. If the code to analyze sits in a folder with one of these
# names, set scope.default_excludes to false to lift the exclusion.
DEFAULT_EXCLUDED_DIRS = (
    ".git", ".hg", ".svn", "node_modules", "__pycache__", ".venv", "venv",
    "target", "dist", "build", ".mypy_cache", ".pytest_cache", ".tox",
    ".idea", ".vscode",
)
# Default excluded names that are also used for source folders. If they hold code files, say so when the scope is set.
AMBIGUOUS_EXCLUDED_DIRS = ("target", "dist", "build")
EXCLUDED_DIR_FILE_LIMIT = 1000
# Old files in Korean repositories may be cp949, so it is tried right after utf-8.
# The final latin-1 reads any byte, so that a few stray nonstandard bytes in old source do not discard the whole file.
TEXT_ENCODINGS = ("utf-8-sig", "cp949", "latin-1")
MAX_FILE_BYTES = 2 * 1024 * 1024
DEFAULT_INCLUDE = ("**/*",)

LANGUAGE_BY_SUFFIX = {
    ".py": "Python", ".rs": "Rust", ".js": "JavaScript", ".jsx": "JavaScript",
    ".ts": "TypeScript", ".tsx": "TypeScript", ".java": "Java", ".kt": "Kotlin",
    ".go": "Go", ".c": "C", ".h": "C/C++ header", ".s": "Assembly", ".asm": "Assembly", ".agc": "Assembly", ".cpp": "C++", ".cc": "C++", ".cxx": "C++",
    ".hpp": "C++", ".hh": "C++", ".hxx": "C++", ".inl": "C++", ".m": "Objective-C", ".mm": "Objective-C",
    ".pc": "Pro*C",
    ".cs": "C#", ".rb": "Ruby", ".php": "PHP", ".swift": "Swift",
    ".scala": "Scala", ".sql": "SQL", ".pks": "SQL", ".pkb": "SQL", ".pls": "SQL", ".plsql": "SQL", ".sh": "Shell", ".bash": "Shell", ".zsh": "Shell", ".r": "R",
    ".ps1": "PowerShell", ".psm1": "PowerShell", ".bat": "Batch", ".cmd": "Batch",
    ".kts": "Kotlin", ".mjs": "JavaScript", ".cjs": "JavaScript", ".vue": "Vue", ".dart": "Dart", ".jsp": "JSP",
}


# Labels written at the start of a line without a colon (DASM, MASM, AGC and so on). Directives and constant definitions are not code locations, so they are left out.
ASSEMBLY_COLUMN_LABEL = re.compile(r"^([A-Za-z0-9_@$?][^\s;#:,()=]*)\s+(\S+)")
ASSEMBLY_NOT_LABELS = frozenset(
    "assume public extrn extern include title page subttl name end if else endif ifdef ifndef org processor seg "
    "section segment global bits macro macro? endm align incbin incdir def redef for rept endr assert static_assert "
    "export purge print println fail warn opt charmap newcharmap setcharmap load endl union nextu endu endc elif shift".split())
# If the second word defines a constant or is a directive that opens or closes a section, the first word is not a code location.
ASSEMBLY_CONSTANT_WORDS = frozenset({"=", "==", "equ", "set", "equals", "segment", "ends", "endp", "group", "struc"})
ASSEMBLY_COMMENT_STARTS = (";", "#", "*", "//")
PRO_C_SUFFIX = ".pc"
EMBEDDED_SQL = re.compile(r"\bEXEC\s+SQL\b", re.IGNORECASE)
# A label is followed by the word of an instruction or directive. If the second word is a number or string, the first word is a directive or instruction that takes arguments.
ASSEMBLY_LITERAL = re.compile(r"""["'<]|[-+]?(?:\d+|0x[0-9a-f]+|\d[0-9a-f]*h|\$[0-9a-f]+|%[01]+),?$""", re.IGNORECASE)


def _assembly_column_label(source: "SourceFile", line: str) -> Optional[str]:
    """Return the name if the first word of the line is a label. The first word counts as a label only in files that indent their instructions."""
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
        source.cache["indented_code"] = indented   # Counted once per file.
    return found.group(1) if indented else None


def _code_part(line: str) -> str:
    """Return the part before a trailing comment ('//', '/*'), so that words such as 'type(...)' in comments are not taken as definitions.

    A '//' inside quotes (an address string, for example) is not a comment, so the line is cut only where the quote count is even.
    """
    # Quotes are counted incrementally. Recounting from the line start at every marker makes the time grow with the square of the length on long lines with many markers.
    double_quotes = single_quotes = counted = 0
    for found in re.finditer(r"//|/\*", line):
        double_quotes += line.count('"', counted, found.start())
        single_quotes += line.count("'", counted, found.start())
        counted = found.start()
        if double_quotes % 2 == 0 and single_quotes % 2 == 0:
            return line[:counted]
    return line


# Relation candidates are searched in code identifiers. Words in comments are neither calls nor references, so comments are stripped by the marker of each language.
SLASH_COMMENT_LANGUAGES = frozenset({"C", "C++", "C/C++ header", "C#", "Java", "JavaScript", "TypeScript", "Go", "Rust",
                                     "Swift", "Kotlin", "Dart", "Scala", "PHP", "Objective-C", "Pro*C", "Vue"})
LINE_COMMENT_MARKERS = {"Python": "#", "Shell": "#", "Ruby": "#", "PowerShell": "#", "R": "#", "SQL": "--",
                        "Assembly": ";", "Perl": "#"}
# Configuration and build formats outside the language table where '#' starts a line comment. Their language name is the extension, so they are registered by extension.
# '.pl' is shared with Prolog, and files without an extension include C headers, so the meaning of '#' differs there and they are not registered.
HASH_COMMENT_SUFFIXES = frozenset({".pm", ".yml", ".yaml", ".toml", ".conf", ".cfg", ".properties", ".cmake", ".mk",
                                   ".tf"})
HASH_COMMENT_FILE_NAMES = frozenset({"makefile", "gnumakefile", "dockerfile", "cmakelists.txt"})


def _cut_marker(line: str, marker: str) -> str:
    """Return the part before a comment marker outside quotes. A '#' marker cuts only after a space, to tell it from uses such as '$#' in shell."""
    start = 0
    double_quotes = single_quotes = 0
    while True:
        index = line.find(marker, start)
        if index < 0:
            return line
        # Quotes are counted incrementally. Recounting from the line start at every marker makes the time grow with the square of the length on long lines with many markers.
        double_quotes += line.count('"', start, index)
        single_quotes += line.count("'", start, index)
        outside = double_quotes % 2 == 0 and single_quotes % 2 == 0
        if outside and (marker != "#" or index == 0 or line[index - 1].isspace()):
            return line[:index]
        start = index + len(marker)


def code_only(source: "SourceFile", line: str) -> str:
    """Return the code part of a line without its comment. Lines of languages and formats with an unknown comment marker are returned as they are."""
    stripped = line.lstrip()
    if source.language == "Assembly" and stripped.startswith(ASSEMBLY_COMMENT_STARTS):
        return ""
    if source.language in SLASH_COMMENT_LANGUAGES:
        return "" if stripped.startswith(("//", "/*", "*")) else _code_part(line)
    marker = LINE_COMMENT_MARKERS.get(source.language) or _hash_comment_marker(source.path)
    return _cut_marker(line, marker) if marker else line


def _hash_comment_marker(path: str) -> Optional[str]:
    """Return '#' for configuration and build files outside the language table where '#' starts a line comment."""
    name = Path(untagged_name(path)).name.lower()
    return "#" if name in HASH_COMMENT_FILE_NAMES or Path(name).suffix in HASH_COMMENT_SUFFIXES else None


def definition_name_at(source: "SourceFile", line_no: int) -> Optional[str]:
    """Return an estimated name of the function definition or function-like macro that starts on the line (languages other than Python).

    Only the shape of the line is checked, without parsing. In languages that define functions with a keyword, a line with the keyword is a definition.
    In other languages, a name followed by an opening parenthesis is a definition if an opening brace comes before any semicolon.
    Declarations (ending in a semicolon) and conditionals are filtered out. This is for reference, so some definitions may be missed.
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
        return None   # Languages searched by keyword are not estimated by line shape.
    found = FIRST_PAREN_NAME.match(_code_part(line))
    if not found or found.group(1) in NOT_DEFINITION_NAMES:
        return None
    if re.search(r"(?<![A-Za-z0-9_])(new|throw|return|await)\s+$", line[:found.start(1)]):
        return None   # Object creation and call statements are not definitions.
    if line.lstrip().startswith(("//", "/*", "*")):
        return None   # Words in a comment line are not definitions.
    if line.count(")") > line.count("("):
        return None   # A line with more closing parentheses continues an expression from the line above (a call inside a multi-line condition).
    following = " ".join(source.lines[line_no - 1:line_no - 1 + DEFINITION_LOOKAHEAD])[found.end():]
    brace, semicolon = following.find("{"), following.find(";")
    return found.group(1) if brace != -1 and (semicolon == -1 or brace < semicolon) else None


def tolerant_output() -> None:
    """Keep characters missing from the console character set from stopping the output.

    The console encoding differs by operating system and environment (cp949 on Korean Windows, for example). Even if map text
    or a file path holds characters missing from that encoding, only those characters are escaped and the output runs to the end.
    """
    # End without an error message when the output is piped to a command such as head that closes first (on operating systems with this signal).
    sigpipe = getattr(signal, "SIGPIPE", None)
    if sigpipe is not None:
        signal.signal(sigpipe, signal.SIG_DFL)
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(errors="backslashreplace")


# The language of an executable script without an extension comes from the interpreter on its first line (#!).
LANGUAGE_BY_INTERPRETER = (
    ("python", "Python"), ("bash", "Shell"), ("zsh", "Shell"), ("ksh", "Shell"), ("dash", "Shell"), ("sh", "Shell"),
    ("perl", "Perl"), ("ruby", "Ruby"), ("node", "JavaScript"), ("pwsh", "PowerShell"), ("php", "PHP"),
)


# In languages that define functions with a keyword, definitions are searched by that keyword, so that calls followed by a block
# (Column(...) { } in Kotlin, callback calls and so on) are not mistaken for definitions.
_NAME = r"([A-Za-z_][A-Za-z0-9_]*)"
# Regular expressions are written so that time stays proportional to line length. One line of an analyzed file can hold hundreds of thousands of characters.
# If two neighboring terms can share the same spaces, or a term that scans to the line end restarts at every word, time grows with the square of the length.
KOTLIN_TYPE_MAX_CHARS = 200   # Longest text accepted as type parameters ('<T>') or a receiver type ('Map<String, Int>.') before a Kotlin function name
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
    # In SQL, the names in statements that create procedures, functions, triggers, views, tables and packages are definitions.
    "SQL": re.compile(r"^\s*create\s+(?:or\s+replace\s+)?(?:definer\s*=\s*\S+\s+)?(?:temp(?:orary)?\s+)?"
                      r"(?:procedure|function|trigger|view|materialized\s+view|table|package(?:\s+body)?)\s+"
                      r"(?:if\s+not\s+exists\s+)?(?:[`\"\[]?[\w$]+[`\"\]]?\.)?[`\"\[]?([A-Za-z_][\w$]*)", re.IGNORECASE),
    "Shell": re.compile(r"^\s*(?:function\s+([A-Za-z_][A-Za-z0-9_-]*)|([A-Za-z_][A-Za-z0-9_-]*)\s*\(\s*\))"),
    # In assembly, labels at the line start, procedure declarations and macro declarations are definitions. Local labels that start with a dot or digit are left out.
    "Assembly": re.compile(r"^([A-Za-z_@$?][A-Za-z0-9_@$?.]*)::?(?!\S)"
                           r"|^\s*([A-Za-z_@$?][A-Za-z0-9_@$?]*)\s+(?:proc|macro)\b"
                           r"|^\s*[.%]?macro\??\s+([A-Za-z_@$?][A-Za-z0-9_@$?]*)", re.IGNORECASE),
}
# Type definitions in languages that declare types with a keyword. They help find where to read in a large file, and grouped declarations are left out.
KEYWORD_TYPE_DEFINITIONS = {
    "Go": re.compile(r"^type\s+" + _NAME + r"\b"),
    "Rust": re.compile(r"^\s*(?:pub(?:\([^)]*\))?\s+)?(?:struct|enum|trait|union)\s+" + _NAME + r"\b"),
}
ASSIGNED_FUNCTION_LANGUAGES = frozenset({"JavaScript", "TypeScript", "Vue"})
# Method definitions inside a class or object ('  async send(message) {'). Call statements do not end with an opening brace.
METHOD_DEFINITION = re.compile(
    r"^\s+(?:(?:public|private|protected|static|async|override|readonly|get|set)\s+)*(?:\*\s*)?([A-Za-z_$#][A-Za-z0-9_$]*)\s*"
    r"(?:<[^>()]*>)?\([^()]*\)\s*(?::[^={]+)?\{\s*$")
ASSIGNED_FUNCTION = re.compile(
    r"\s*(?:export\s+)?(?:default\s+)?(?:const|let|var)\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*(?::[^=]*)?=\s*"
    r"(?:async\s*)?(?:function\b|\([^()]*\)\s*(?::[^=]*)?=>|\(\s*$|[A-Za-z_$][A-Za-z0-9_$]*\s*=>)")


# Names in annotations (@Module(...)) and member calls (a.b(), a->b()) are not definitions.
FIRST_PAREN_NAME = re.compile(r"[^(]*?(?<![A-Za-z0-9_.>@])([A-Za-z_][A-Za-z0-9_]*)\s*\(")
MACRO_DEFINITION = re.compile(r"\s*#\s*define\s+([A-Za-z_][A-Za-z0-9_]*)\(")
NOT_DEFINITION_NAMES = frozenset(
    "if for while switch return sizeof catch defined else do new delete throw typeof assert case try synchronized using lock "
    "void int char long short unsigned signed float double bool static struct union enum const "
    "__attribute__ __declspec".split())   # Compiler attributes are not definitions even with parentheses.
DEFINITION_LOOKAHEAD = 6
# Languages whose function definitions are estimated by line shape. The inventory lists definition positions for them.
SHAPE_LANGUAGES = frozenset({"C", "C++", "C/C++ header", "Java", "C#", "Objective-C", "Pro*C", "Dart"})
TYPE_DEFINITION = re.compile(r"^\s*(?:(?:public|private|protected|internal|static|final|abstract|sealed|partial|export|default)\s+)*"
                             r"(?:enum\s+(?:class|struct)|class|interface|enum|record|struct)\s+([A-Za-z_][A-Za-z0-9_]*)")
# A type name followed by a function name and parentheses is a function returning that type (struct foo *bar(...)).
TYPE_RETURNING_FUNCTION = re.compile(r"[*&\s]*[A-Za-z_][A-Za-z0-9_]*\s*\(")


def _without_trailing_comment(text: str) -> str:
    """Strip trailing spaces and comments ('//' comments and '/* */' comments that close at the line end).

    Positions are searched directly, because a regular expression takes time that grows with the square of the line length on long runs of spaces or '/*'.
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
    """Return an estimated name of the type definition (class, struct, enum and so on) that starts on the line.

    Variable declarations, forward declarations (struct stat buf; struct stat;), initialized variables (struct a b = {)
    and functions that return the type are not type definitions.
    """
    found = TYPE_DEFINITION.match(line)
    if not found:
        return None
    rest = line[found.end():]
    before_brace = rest.split("{")[0]
    if TYPE_RETURNING_FUNCTION.match(rest) or "=" in before_brace:
        return None
    if rest.strip() and not rest.strip().strip("*&"):
        return None   # A line that ends in a pointer mark, such as 'struct cpu*', is the return type of the function on the next line.
    if "{" not in rest and _without_trailing_comment(rest).endswith(";"):
        return None
    return found.group(1)


class CodeMapError(Exception):
    """An error that the user can fix by changing the input or the code map."""


def untagged_name(path: str) -> str:
    """Strip the tag after '#' from the file name in a path ('x.conf#package-name' becomes 'x.conf').

    The tag is attached to file names, so a '#' in a folder name stays as it is.
    """
    name = Path(path).name
    return name.split("#")[0] or name


def _interpreter_name(first_line: str) -> str:
    """Return the interpreter name from an interpreter line ('#!/usr/bin/env python3').

    Only the last segment of the path is checked, so that folder names such as '/usr/share/...' are not read as an interpreter.
    On a line that goes through env, the interpreter is the next word after options and variable assignments.
    """
    words = [Path(word).name for word in first_line[2:].split() if not word.startswith("-") and "=" not in word]
    if words and words[0] == "env":
        words = words[1:]
    return words[0] if words else ""


@dataclass
class SourceFile:
    path: str            # POSIX path relative to the scope root
    lines: List[str]
    sha256: str
    encoding: str
    # Holds analysis results that are needed once per file (the definition list and so on), so that they are not computed again for every location in the file.
    cache: Dict[str, object] = field(default_factory=dict, repr=False, compare=False)

    def _has_embedded_sql(self) -> bool:
        """'.pc' is also the extension of pkg-config files, so only files with embedded SQL markers count as Pro*C."""
        found = self.cache.get("embedded_sql")
        if found is None:
            found = self.cache["embedded_sql"] = any(EMBEDDED_SQL.search(line) for line in self.lines)
        return found

    @property
    def language(self) -> str:
        # For a file name with a tag after the extension, such as 'x.conf#package-name', the tag is stripped first.
        suffix = Path(untagged_name(self.path)).suffix.lower()
        if suffix in LANGUAGE_BY_SUFFIX and not (suffix == PRO_C_SUFFIX and not self._has_embedded_sql()):
            return LANGUAGE_BY_SUFFIX[suffix]
        first_line = self.lines[0] if self.lines else ""
        if first_line.startswith("#!"):
            name = _interpreter_name(first_line)
            for interpreter, language in LANGUAGE_BY_INTERPRETER:
                if name.startswith(interpreter):
                    return language
        return suffix.lstrip(".") or "other"

    def is_target(self, line_no: int) -> bool:
        """Whether the line is a target line. A target line is any line that is not blank.

        Comment syntax differs by language, so comment lines are not told apart. This definition
        applies to every language in the same way.
        """
        # A line number outside the range, such as a whole-file location on an empty file, is not a target line.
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
    unmatched_patterns: List[str] = field(default_factory=list)   # scope patterns that match no file
    default_excluded: List[Dict[str, object]] = field(default_factory=list)   # default excluded folders that hold code files

    @property
    def digest(self) -> str:
        """Digest of the whole scope. It identifies the version of the code that the diagram was checked against."""
        hasher = hashlib.sha256()
        for path in sorted(self.files):
            hasher.update(f"{path}\0{self.files[path].sha256}\n".encode("utf-8"))
        return hasher.hexdigest()


@functools.lru_cache(maxsize=None)
def glob_to_regex(pattern: str) -> "re.Pattern[str]":
    """Turn a glob with '**' into a regular expression.

    Whole-path glob matching in pathlib exists only in recent Python versions, so the conversion is done here.
    The same pattern is matched against every file in scope, so the converted result is kept and reused.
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
READ_FAIL_BINARY = "cannot be read as text (contains NUL characters, so treated as binary)"
READ_FAIL_ENCODING = "cannot be read as text (does not decode with any supported character encoding)"
READ_FAIL_SPECIAL = "not a regular file (pipe, socket, device file and so on)"
READ_FAIL_SYSTEM = "the operating system refused to read it"


def split_lines(text: str) -> List[str]:
    """Split lines by the same rule as editors (LF, CRLF, CR).

    str.splitlines also splits at other control characters such as form feeds, which shifts line numbers from those in an editor.
    """
    lines = LINE_BREAK.split(text)
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def _read_text(file_path: Path) -> Tuple[Optional[Tuple[str, str]], str]:
    """Read a file as text. If it cannot be read, return the reason."""
    # Old source files pad the end with NUL and end-of-file characters. If only padding follows the first NUL, it is not content and is stripped.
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
    """Count the code files inside a default excluded folder that match the scope patterns (up to a limit)."""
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
    """Estimate from the fixed part of the include patterns before any wildcard whether files in scope can exist under the folder."""
    prefix = folder + "/"
    if matches_any(folder, scope.exclude) or matches_any(prefix + "_", scope.exclude):
        return False
    fixed_parts = [re.split(r"[*?]", pattern, 1)[0] for pattern in scope.include]
    return any(prefix.startswith(fixed) or fixed.startswith(prefix) for fixed in fixed_parts)


def collect_files(scope: Scope) -> ScopeFiles:
    """Read the text files in scope. Files that cannot be read are listed with the reason."""
    if not scope.root.is_dir():
        raise CodeMapError(f"scope root folder not found: {scope.root}")
    result = ScopeFiles()
    # A pattern that matches no file means the scope differs from the intent, so it is reported separately.
    patterns = {p: glob_to_regex(p) for p in (*scope.include, *scope.exclude)}
    matched = set()
    for dir_path, dir_names, file_names in os.walk(scope.root):
        if scope.default_excludes:
            for name in sorted(set(dir_names) & set(AMBIGUOUS_EXCLUDED_DIRS)):
                folder = Path(dir_path) / name
                # A linked folder can point outside the scope root, so its files are not counted.
                count = 0 if folder.is_symlink() else _count_code_files(folder, scope)
                if count:
                    result.default_excluded.append({"path": folder.relative_to(scope.root).as_posix(), "code_files": count})
            dir_names[:] = [d for d in dir_names if d not in DEFAULT_EXCLUDED_DIRS]
        dir_names.sort()
        for name in dir_names:
            folder = Path(dir_path) / name
            rel = folder.relative_to(scope.root).as_posix()
            # Linked folders are not followed. They are listed as unread so that a folder does not drop out of the scope without notice.
            if folder.is_symlink() and _may_hold_scope_files(rel, scope):
                result.skipped.append({"path": rel, "reason": f"symbolic link folder (target {os.readlink(folder)})"})
        for name in sorted(file_names):
            full = Path(dir_path) / name
            rel = full.relative_to(scope.root).as_posix()
            matched.update(p for p, regex in patterns.items() if regex.match(rel))
            if not matches_any(rel, scope.include) or matches_any(rel, scope.exclude):
                continue
            if full.is_symlink():
                # A link can point to a file outside the repository or count the same content twice, so links are not followed.
                result.skipped.append({"path": rel, "reason": f"symbolic link (target {os.readlink(full)})"})
                continue
            try:
                status = full.stat()
                if not stat.S_ISREG(status.st_mode):
                    # Reading a special file such as a named pipe may never end.
                    result.skipped.append({"path": rel, "reason": READ_FAIL_SPECIAL})
                    continue
                if status.st_size > MAX_FILE_BYTES:
                    result.skipped.append({"path": rel, "reason": "over the file size limit"})
                    continue
                decoded, fail_reason = _read_text(full)
            except OSError as exc:
                # One file without permission must not stop the survey of the whole scope, so the reason is recorded and the survey goes on.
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


# Entries in scope that are lists of strings, with the examples shown in error messages
SCOPE_LIST_EXAMPLES = {"include": "src/**/*.py", "exclude": "**/test_*.py", "reviewed_conditions": "CONFIG_X86"}


def scope_from_map(map_data: dict, map_path: Path) -> Scope:
    """Read the scope of a code map. A relative root is resolved from the folder of the map file."""
    raw = map_data.get("scope")
    if not isinstance(raw, dict) or "root" not in raw:
        raise CodeMapError("the code map needs scope.root")
    if not isinstance(raw["root"], str):
        raise CodeMapError("scope.root must be a folder path string")
    # A string in place of a list would be read character by character and change the scope and the notes, so the type is checked first.
    for key, example in SCOPE_LIST_EXAMPLES.items():
        value = raw.get(key)
        if value is not None and not (isinstance(value, list) and all(isinstance(item, str) for item in value)):
            raise CodeMapError(f"scope.{key} must be a list of strings (example: [\"{example}\"])")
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
        # Read as utf-8-sig so that a BOM added by a Windows editor does not break loading.
        data = json.loads(map_path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        raise CodeMapError(f"code map file not found: {map_path}")
    except OSError as exc:
        raise CodeMapError(f"cannot read the code map file: {map_path} ({exc.strerror})")
    except UnicodeDecodeError:
        raise CodeMapError(f"the code map is not UTF-8: {map_path} (save it again as UTF-8)")
    except json.JSONDecodeError as exc:
        raise CodeMapError(f"JSON syntax error in the code map: {exc}")
    if not isinstance(data, dict):
        raise CodeMapError("the top level of the code map must be an object")
    return data


def prepare_output(path: str) -> Path:
    """Create the output folder if it is missing, so that a missing folder does not end with the same exit code as a failed check."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    return target


def merge_ranges(numbers: Iterable[int]) -> List[Tuple[int, int]]:
    """Sort line numbers and merge them into continuous ranges."""
    ranges: List[Tuple[int, int]] = []
    for n in sorted(numbers):
        if ranges and n == ranges[-1][1] + 1:
            ranges[-1] = (ranges[-1][0], n)
        else:
            ranges.append((n, n))
    return ranges
