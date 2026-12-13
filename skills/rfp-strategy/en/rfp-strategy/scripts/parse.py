#!/usr/bin/env python3
"""
Convert document files to Markdown (.md).

Engine mapping
    PDF  -> markitdown (body) + pdfplumber (tables, separate file only when tables exist)
    HWPX -> python-hwpx-automation to_markdown -> python-hwpx TextExtractor -> BeautifulSoup XML parsing
    HWP  -> python-hwpx-automation to_markdown -> rhwp HWPX conversion, then the HWPX path -> pyhwp hwp5txt
    Other -> markitdown

Usage
    python parse.py <input file> <output file.md>
    python parse.py <input file> <output folder> --chunk [--chunk-size 2000]

Hancom specification notice
    본 제품은 한컴의 HWP 문서 파일(.hwp) 공개 문서를 참고하여 개발하였습니다.
    (This product was developed with reference to the HWP document file (.hwp) specification published by Hancom.)
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
DEFAULT_CHUNK_SIZE = 2000          # default characters per chunk
CHUNK_OVERSIZE_RATIO = 1.5         # re-split by paragraph when a heading chunk exceeds this multiple
HWP5TXT_TIMEOUT_SEC = 60           # time limit for hwp5txt
# Supported range of python-hwpx and python-hwpx-automation (lower bound inclusive, upper bound exclusive).
# Both packages remove public names only at a major boundary, so the upper bound is the next major. The lower bound is the version this script was verified with
HWPX_VERSION_RANGE = ("7.3.1", "8")
HWPX_AUTOMATION_VERSION_RANGE = ("8.3.1", "9")
HWPX_PIP_SPEC = '"python-hwpx>={},<{}" "python-hwpx-automation>={},<{}"'.format(
    *HWPX_VERSION_RANGE, *HWPX_AUTOMATION_VERSION_RANGE)
HWPX_FALLBACK_NOTE = "tables may not come out as Markdown tables"

# HWP -> HWPX conversion command of rhwp (https://github.com/edwardkim/rhwp). rhwp command names can change, so
# if this name is missing in the current version, find the command with the same function in `rhwp --help` and replace it (checked with v0.9.2)
RHWP_HWPX_COMMAND = "export-hwpx"
RHWP_TIMEOUT_SEC = 300
# Folder where the rhwp setup steps in SKILL.md place the release binary. rhwp is found here even when it is not on PATH
RHWP_LOCAL_BIN = Path.home() / ".local" / "bin"

MARKITDOWN_FORMATS = {
    ".docx", ".doc", ".pptx", ".ppt", ".xlsx", ".xls",
    ".csv", ".json", ".xml", ".html", ".htm", ".txt", ".epub",
    ".jpg", ".jpeg", ".png", ".gif", ".webp", ".wav", ".mp3", ".zip",
}


# ---------------------------------------------------------------------------
# Format detection
# ---------------------------------------------------------------------------
def detect_format(filepath: str) -> str:
    ext = Path(filepath).suffix.lower()
    if ext == ".hwpx":
        return "hwpx"
    if ext == ".hwp":
        return "hwp"
    if ext == ".pdf":
        return "pdf"
    if ext in MARKITDOWN_FORMATS:
        return "markitdown"
    return "unknown"


# ---------------------------------------------------------------------------
# PDF: body with markitdown, tables with pdfplumber
# ---------------------------------------------------------------------------
def parse_pdf(filepath: str) -> tuple:
    """Extract PDF body text. Table structure is lost here, so extract_pdf_tables handles tables."""
    return parse_with_markitdown(filepath), "markitdown"


def extract_pdf_tables(filepath: str) -> Optional[str]:
    """Return PDF tables as Markdown tables, or None if there are no tables."""
    import pdfplumber

    all_tables_md = []
    with pdfplumber.open(filepath) as pdf:
        for page_num, page in enumerate(pdf.pages, 1):
            for tbl_num, tbl in enumerate(page.extract_tables(), 1):
                md = _table_to_md(tbl)
                if md:
                    all_tables_md.append(f"### Page {page_num} Table {tbl_num}\n\n{md}")
    return "\n\n".join(all_tables_md) if all_tables_md else None


# ---------------------------------------------------------------------------
# markitdown (shared)
# ---------------------------------------------------------------------------
def parse_with_markitdown(filepath: str) -> str:
    from markitdown import MarkItDown

    result = MarkItDown(enable_plugins=False).convert(filepath)
    return result.text_content or ""


# ---------------------------------------------------------------------------
# HWPX: try to_markdown first because it renders tables as Markdown tables
# ---------------------------------------------------------------------------
def parse_hwpx(filepath: str) -> tuple:
    """Move to the next engine when one raises an error or returns nothing."""
    engines = [
        (hwpx_to_markdown, "python-hwpx-automation/to_markdown"),
        (_parse_hwpx_text_extractor, "python-hwpx/TextExtractor"),
    ]
    failures, result = [], None
    for func, name in engines:
        try:
            text = func(filepath)
        except Exception as e:
            failures.append(f"{name} failed: {e}")
            print(f"[INFO] {failures[-1]}", file=sys.stderr)
            continue
        if text and text.strip():
            result = (text, name)
            break
        failures.append(f"{name} returned no text")
        print(f"[INFO] {failures[-1]}", file=sys.stderr)
    if result is None:
        result = (_parse_hwpx_xml(filepath), "BeautifulSoup/XML")
    if failures:   # result of a path other than the first choice
        print(f"[WARN] converted with {result[1]} (first choice {failures[0]}). {HWPX_FALLBACK_NOTE}", file=sys.stderr)
    return result


def version_numbers(version):
    return tuple(int(n) for n in version.split("+")[0].split(".") if n.isdigit())


def hwpx_version_supported(version):
    """True if the python-hwpx version is inside HWPX_VERSION_RANGE. A version string without readable numbers passes unchecked"""
    found = version_numbers(version)
    low, high = (version_numbers(v) for v in HWPX_VERSION_RANGE)
    return len(found) < 2 or low <= found < high


def hwpx_to_markdown(path):
    """First-choice path that writes tables as Markdown tables"""
    try:
        import hwpx
        if not hwpx_version_supported(hwpx.__version__):
            raise ImportError(f"python-hwpx {hwpx.__version__} is outside the supported range")
        from hwpx_automation.markdown import to_markdown
    except ImportError as exc:
        # a failure caused by the installed packages carries the install command and moves on to the next path
        raise RuntimeError(f"{exc}. Install with: pip install {HWPX_PIP_SPEC}") from exc
    return to_markdown(str(path), include_tables=True)


def _parse_hwpx_text_extractor(filepath: str) -> str:
    from hwpx.tools.text_extractor import TextExtractor

    with TextExtractor(filepath) as ext:
        return ext.extract_text(
            paragraph_separator="\n\n", skip_empty=True,
            include_nested=True, object_behavior="skip", preserve_breaks=True,
        )


def _parse_hwpx_xml(filepath: str) -> str:
    """HWPX is XML inside a ZIP, so read the section XML directly."""
    import zipfile
    from bs4 import BeautifulSoup

    texts, tables_md = [], []
    with zipfile.ZipFile(filepath, "r") as zf:
        sections = sorted(n for n in zf.namelist()
                          if n.startswith("Contents/section") and n.endswith(".xml"))
        for name in sections:
            soup = BeautifulSoup(zf.read(name).decode("utf-8"), "lxml-xml")
            for p in soup.find_all("hp:p"):
                t = p.get_text(strip=True)
                if t:
                    texts.append(t)
            for tbl in soup.find_all("hp:tbl"):
                rows = [[c.get_text(strip=True) for c in r.find_all("hp:tc")]
                        for r in tbl.find_all("hp:tr")]
                if rows:
                    tables_md.append(_rows_to_md(rows))
    body = "\n\n".join(texts)
    if tables_md:
        body += "\n\n" + "\n\n".join(tables_md)
    return body


# ---------------------------------------------------------------------------
# HWP: to_markdown first, then rhwp HWPX conversion, then pyhwp
# ---------------------------------------------------------------------------
def parse_hwp(filepath: str) -> tuple:
    """python-hwpx can also open HWP 5.0 files, so try to_markdown first because it writes tables as Markdown tables."""
    engines = [
        (hwpx_to_markdown, "python-hwpx-automation/to_markdown"),
        (_parse_hwp_rhwp, "rhwp/export-hwpx"),
        (_parse_hwp_pyhwp, "pyhwp/hwp5txt"),
    ]
    failures = []
    for func, name in engines:
        try:
            text = func(filepath)
        except Exception as e:
            failures.append(f"{name} failed: {e}")
            print(f"[INFO] {failures[-1]}", file=sys.stderr)
            continue
        if text and text.strip():
            return text, name
        failures.append(f"{name} returned no text")
        print(f"[INFO] {failures[-1]}", file=sys.stderr)
    raise RuntimeError(" / ".join(failures))


def _find_rhwp() -> Optional[str]:
    """rhwp on PATH, otherwise rhwp in RHWP_LOCAL_BIN or in the folder where cargo install places executables"""
    found = shutil.which("rhwp")
    if found:
        return found
    roots = (os.environ.get("CARGO_INSTALL_ROOT"), os.environ.get("CARGO_HOME"), os.path.expanduser("~/.cargo"))
    folders = [RHWP_LOCAL_BIN] + [Path(root) / "bin" for root in roots if root]
    for cand in (folder / name for folder in folders for name in ("rhwp", "rhwp.exe")):
        if cand.is_file() and os.access(cand, os.X_OK):
            return str(cand)
    return None


def _parse_hwp_rhwp(filepath: str) -> str:
    """Convert HWP to HWPX with rhwp, then run the HWPX path. Tables come out as Markdown tables."""
    rhwp = _find_rhwp()
    if not rhwp:
        raise RuntimeError("rhwp executable not found")
    with tempfile.TemporaryDirectory() as tmp:
        hwpx_path = Path(tmp) / (Path(filepath).stem + ".hwpx")
        result = subprocess.run([rhwp, RHWP_HWPX_COMMAND, filepath, str(hwpx_path)],
                                capture_output=True, text=True, timeout=RHWP_TIMEOUT_SEC)
        if result.returncode != 0 or not hwpx_path.exists():
            raise RuntimeError((result.stderr or result.stdout).strip()[-200:] or f"exit code {result.returncode}")
        return parse_hwpx(str(hwpx_path))[0]


def _parse_hwp_pyhwp(filepath: str) -> str:
    """Run pyhwp's hwp5txt as a separate process. Tables are replaced with <표>."""
    # run hwp5txt with the current Python so the same environment's pyhwp is used regardless of PATH
    # hwp5txt writes UTF-8 bytes, so decode as UTF-8 regardless of the OS default encoding
    cmd = [sys.executable, "-c", "import sys; from hwp5.hwp5txt import main; sys.exit(main())", filepath]
    result = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace",
                            timeout=HWP5TXT_TIMEOUT_SEC)
    if result.returncode != 0:
        raise RuntimeError(f"hwp5txt failed: {result.stderr.strip()[-200:]}")
    if not result.stdout.strip():
        raise RuntimeError("hwp5txt returned empty output")
    return result.stdout


# ---------------------------------------------------------------------------
# Table and text cleanup
# ---------------------------------------------------------------------------
def _clean_cell(text: Optional[str]) -> str:
    if not text:
        return ""
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    text = re.sub(r"[^\S\n]{2,}", " ", text)
    return text.strip()


def _table_to_md(table: list) -> str:
    if not table or not table[0]:
        return ""
    max_cols = max(len(r) for r in table)
    rows = []
    for row in table:
        cells = [_clean_cell(c).replace("\n", " ") for c in row]
        rows.append(cells + [""] * (max_cols - len(cells)))
    return _build_md_table(rows)


def _rows_to_md(rows: list) -> str:
    if not rows:
        return ""
    max_cols = max(len(r) for r in rows)
    return _build_md_table([r + [""] * (max_cols - len(r)) for r in rows])


def _build_md_table(rows: list) -> str:
    if not rows:
        return ""
    head = "| " + " | ".join(rows[0]) + " |"
    sep = "| " + " | ".join(["---"] * len(rows[0])) + " |"
    body = ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return "\n".join([head, sep] + body)


def postprocess(text: str) -> str:
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    text = re.sub(r"[^\S\n]{2,}", " ", text)
    text = text.replace("\f", "\n\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def build_metadata(source, fmt, engine, char_count, chunk_idx=None, total=None) -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    lines = ["---", f"source: {source}", f"format: {fmt}", f"parsed_at: {now}",
             f"engine: {engine}", f"char_count: {char_count}"]
    if chunk_idx is not None:
        lines.append(f"chunk: {chunk_idx}")
    if total is not None:
        lines.append(f"total_chunks: {total}")
    lines.append("---")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Chunking: group by heading, re-split oversized groups by paragraph
# ---------------------------------------------------------------------------
def chunk_by_heading(text: str, size: int = DEFAULT_CHUNK_SIZE) -> list:
    pat = re.compile(r"^(#{1,6}\s)", re.MULTILINE)
    parts = pat.split(text)
    sections, i = [], 0
    while i < len(parts):
        if pat.match(parts[i]) and i + 1 < len(parts):
            sections.append(parts[i] + parts[i + 1])
            i += 2
        else:
            if parts[i].strip():
                sections.append(parts[i])
            i += 1

    chunks, cur = [], ""
    for sec in sections:
        if len(cur) + len(sec) > size and cur.strip():
            chunks.append(cur.strip())
            cur = sec
        else:
            cur = cur + "\n\n" + sec if cur else sec
    if cur.strip():
        chunks.append(cur.strip())

    final = []
    for c in chunks:
        if len(c) <= size * CHUNK_OVERSIZE_RATIO:
            final.append(c)
            continue
        sub = ""
        for p in c.split("\n\n"):
            if len(sub) + len(p) > size and sub.strip():
                final.append(sub.strip())
                sub = p
            else:
                sub = sub + "\n\n" + p if sub else p
        if sub.strip():
            final.append(sub.strip())
    return final if final else [text]


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------
def parse(filepath: str, fmt: str) -> tuple:
    if fmt == "hwpx":
        return parse_hwpx(filepath)
    if fmt == "hwp":
        return parse_hwp(filepath)
    if fmt == "pdf":
        return parse_pdf(filepath)
    return parse_with_markitdown(filepath), "markitdown"


def write_outputs(args, text: str, src: str, stem: str, ext: str, engine: str) -> None:
    if args.chunk:
        out_dir = Path(args.output)
        out_dir.mkdir(parents=True, exist_ok=True)
        chunks = chunk_by_heading(text, args.chunk_size)
        print(f"[INFO] chunks: {len(chunks)}")
        for idx, chunk in enumerate(chunks, 1):
            meta = build_metadata(src, ext, engine, len(chunk), idx, len(chunks))
            (out_dir / f"{stem}_chunk_{idx:03d}.md").write_text(meta + "\n\n" + chunk, encoding="utf-8")
    else:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(build_metadata(src, ext, engine, len(text)) + "\n\n" + text, encoding="utf-8")
        print(f"[INFO] saved: {out}")


def write_pdf_tables(args, src: str, stem: str, ext: str) -> None:
    try:
        tables_md = extract_pdf_tables(args.input)
    except Exception as e:
        print(f"[WARN] table extraction failed: {e}", file=sys.stderr)
        return
    if not tables_md:
        print("[INFO] no tables in PDF (no table file created)")
        return
    base = Path(args.output) if args.chunk else Path(args.output).parent
    tbl_path = base / f"{stem}_tables.md"
    meta = build_metadata(src, ext, "pdfplumber", len(tables_md))
    tbl_path.write_text(meta + "\n\n" + tables_md, encoding="utf-8")
    print(f"[INFO] table file: {tbl_path}")


def main():
    ap = argparse.ArgumentParser(description="Convert document files to Markdown")
    ap.add_argument("input", help="input file path")
    ap.add_argument("output", help="output file path, or output folder for chunks")
    ap.add_argument("--chunk", action="store_true", help="split by heading and save as multiple files")
    ap.add_argument("--chunk-size", type=int, default=DEFAULT_CHUNK_SIZE)
    args = ap.parse_args()

    if not os.path.exists(args.input):
        print(f"[ERROR] file not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    fmt = detect_format(args.input)
    if fmt == "unknown":
        print(f"[ERROR] unsupported format: {Path(args.input).suffix}", file=sys.stderr)
        sys.exit(1)

    src = Path(args.input).name
    stem = Path(args.input).stem
    ext = Path(args.input).suffix.lower().lstrip(".")
    print(f"[INFO] input: {src} | format: {fmt}")

    try:
        text, engine = parse(args.input, fmt)
    except Exception as e:
        print(f"[ERROR] conversion failed: {e}", file=sys.stderr)
        sys.exit(1)

    text = postprocess(text)
    print(f"[INFO] engine: {engine} | characters: {len(text):,}")
    if not text:
        print("[WARN] no text extracted. OCR is needed if this is a scanned image document", file=sys.stderr)

    write_outputs(args, text, src, stem, ext, engine)
    if fmt == "pdf":
        write_pdf_tables(args, src, stem, ext)
    print("[INFO] done")


if __name__ == "__main__":
    main()
