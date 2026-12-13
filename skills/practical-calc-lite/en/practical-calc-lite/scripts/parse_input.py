"""Convert input documents to Markdown so figures can be read and checked.

Engines
  .pdf                       markitdown (text) + pdfplumber (tables, separate file if any)
  .hwpx                      python-hwpx-automation to_markdown -> python-hwpx TextExtractor -> raw XML text
  .hwp                       python-hwpx-automation to_markdown -> rhwp HWPX conversion, then the .hwpx engines
                             -> pyhwp hwp5txt (tables become <표>)
  .docx .pptx .xlsx .xls .csv .json .xml .html .htm .txt .md .epub .zip   markitdown
Only local files are accepted.

Hancom specification notice: 본 제품은 한컴의 HWP 문서 파일(.hwp) 공개 문서를 참고하여 개발하였습니다.
(This product was developed with reference to the HWP document file (.hwp) specification published by Hancom.)

Usage
  python parse_input.py INPUT OUTPUT.md
  python parse_input.py INPUT OUTPUT_DIR --chunk [--chunk-size 2000]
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

MARKITDOWN_EXTENSIONS = {".docx", ".pptx", ".xlsx", ".xls", ".csv", ".json", ".xml",
                         ".html", ".htm", ".txt", ".md", ".epub", ".zip"}
CHUNK_SIZE_DEFAULT = 2000
CHUNK_OVERFLOW_RATIO = 1.5
# Supported range of python-hwpx and python-hwpx-automation (lower bound inclusive, upper bound exclusive).
# Both packages remove public names only at a major boundary, so the upper bound is the next major.
# The lower bound is the version this script was verified with.
HWPX_VERSION_RANGE = ("7.3.1", "8")
HWPX_AUTOMATION_VERSION_RANGE = ("8.3.1", "9")
HWPX_PIP_SPEC = '"python-hwpx>={},<{}" "python-hwpx-automation>={},<{}"'.format(
    *HWPX_VERSION_RANGE, *HWPX_AUTOMATION_VERSION_RANGE)
HWPX_FALLBACK_NOTE = "tables may not come out as Markdown tables"

HWP5TXT_TIMEOUT_SEC = 60
# HWP -> HWPX conversion command of rhwp (https://github.com/edwardkim/rhwp). rhwp command names can change, so if this
# name is missing in the current version, find the command with the same function in `rhwp --help` (checked with v0.9.2)
RHWP_HWPX_COMMAND = "export-hwpx"
RHWP_TIMEOUT_SEC = 300
# Folder where the rhwp setup steps in SKILL.md place the release binary; rhwp is found here even when it is not on PATH
RHWP_LOCAL_BIN = Path.home() / ".local" / "bin"


class ParseError(RuntimeError):
    """Raised when a document cannot be converted; message is shown to the user."""


# ---------------------------------------------------------------- engines
def parse_markitdown(path):
    from markitdown import MarkItDown
    return MarkItDown(enable_plugins=False).convert(str(path)).text_content or ""


def parse_pdf_tables(path):
    """Return Markdown for every table pdfplumber detects, or None."""
    import pdfplumber
    blocks = []
    with pdfplumber.open(str(path)) as pdf:
        for page_no, page in enumerate(pdf.pages, 1):
            for table_no, table in enumerate(page.extract_tables(), 1):
                md = rows_to_markdown(table)
                if md:
                    blocks.append(f"### Page {page_no} Table {table_no}\n\n{md}")
    return "\n\n".join(blocks) or None


def version_numbers(version):
    return tuple(int(n) for n in version.split("+")[0].split(".") if n.isdigit())


def hwpx_version_supported(version):
    """True if the python-hwpx version is inside HWPX_VERSION_RANGE. A version string without readable numbers passes unchecked."""
    found = version_numbers(version)
    low, high = (version_numbers(v) for v in HWPX_VERSION_RANGE)
    return len(found) < 2 or low <= found < high


def hwpx_to_markdown(path):
    """First choice: the converter that writes tables as Markdown tables."""
    try:
        import hwpx
        if not hwpx_version_supported(hwpx.__version__):
            raise ImportError(f"python-hwpx {hwpx.__version__} is outside the supported range")
        from hwpx_automation.markdown import to_markdown
    except ImportError as exc:
        # a failure caused by the installed packages carries the install command and moves on to the next engine
        raise RuntimeError(f"{exc}. Install with: pip install {HWPX_PIP_SPEC}") from exc
    return to_markdown(str(path), include_tables=True)


def parse_hwpx(path):
    try:
        return hwpx_to_markdown(path), "python-hwpx-automation to_markdown"
    except Exception as first:  # packages missing, outside the supported range, or conversion error
        first_error = first
    try:
        from hwpx.tools.text_extractor import TextExtractor
        with TextExtractor(str(path)) as extractor:
            text = extractor.extract_text(paragraph_separator="\n\n", skip_empty=True,
                                          include_nested=True, object_behavior="skip",
                                          preserve_breaks=True)
        engine = "python-hwpx TextExtractor"
    except Exception as second:
        print(f"[INFO] TextExtractor failed: {second}", file=sys.stderr)
        text, engine = parse_hwpx_xml(path), "raw XML text"
    print(f"[WARN] converted with {engine} (first choice to_markdown failed: {first_error}); {HWPX_FALLBACK_NOTE}",
          file=sys.stderr)
    return text, engine


def parse_hwpx_xml(path):
    """Last resort: read <hp:t> text runs paragraph by paragraph from the section XML."""
    import zipfile
    import xml.etree.ElementTree as ET
    texts = []
    with zipfile.ZipFile(path) as archive:
        sections = sorted(n for n in archive.namelist()
                          if re.fullmatch(r"Contents/section\d+\.xml", n))
        for name in sections:
            root = ET.fromstring(archive.read(name))
            for para in root.iter():
                if not para.tag.endswith("}p"):
                    continue
                # direct runs only, so text of nested table paragraphs is not repeated
                line = "".join("".join(t.itertext()) for run in para if run.tag.endswith("}run")
                               for t in run if t.tag.endswith("}t"))
                if line.strip():
                    texts.append(line.strip())
    return "\n\n".join(texts)


def find_rhwp():
    """rhwp on PATH, otherwise rhwp in RHWP_LOCAL_BIN or in the folder where cargo install places executables."""
    found = shutil.which("rhwp")
    if found:
        return found
    roots = (os.environ.get("CARGO_INSTALL_ROOT"), os.environ.get("CARGO_HOME"), os.path.expanduser("~/.cargo"))
    folders = [RHWP_LOCAL_BIN] + [Path(root) / "bin" for root in roots if root]
    for cand in (folder / name for folder in folders for name in ("rhwp", "rhwp.exe")):
        if cand.is_file() and os.access(cand, os.X_OK):
            return str(cand)
    return None


def parse_hwp_rhwp(path):
    """Convert HWP to HWPX with rhwp, then run the .hwpx engines. Tables come out as Markdown tables."""
    rhwp = find_rhwp()
    if not rhwp:
        raise ParseError("rhwp executable not found")
    with tempfile.TemporaryDirectory() as tmp:
        hwpx_path = Path(tmp) / (path.stem + ".hwpx")
        result = subprocess.run([rhwp, RHWP_HWPX_COMMAND, str(path), str(hwpx_path)],
                                capture_output=True, text=True, timeout=RHWP_TIMEOUT_SEC)
        if result.returncode != 0 or not hwpx_path.exists():
            raise ParseError((result.stderr or result.stdout).strip()[-200:] or f"exit code {result.returncode}")
        return parse_hwpx(hwpx_path)[0]


def parse_hwp_pyhwp(path):
    """Run pyhwp's hwp5txt with the current Python so the same environment's pyhwp is used regardless of PATH."""
    # hwp5txt writes UTF-8 bytes, so decode as UTF-8 regardless of the OS default encoding
    cmd = [sys.executable, "-c", "import sys; from hwp5.hwp5txt import main; sys.exit(main())", str(path)]
    result = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace",
                            timeout=HWP5TXT_TIMEOUT_SEC)
    if result.returncode != 0 or not result.stdout.strip():
        raise ParseError(result.stderr.strip()[-200:] or "hwp5txt produced no output")
    print("[WARN] converted with pyhwp hwp5txt; tables and figures are replaced by <표> and <그림>",
          file=sys.stderr)
    return result.stdout


def parse_hwp(path):
    """Try to_markdown, rhwp HWPX conversion, then pyhwp.
    python-hwpx also opens HWP 5.0 files, so to_markdown comes first because it writes tables as Markdown tables."""
    errors = []
    for engine, convert_hwp in (("python-hwpx-automation to_markdown", hwpx_to_markdown),
                                ("rhwp export-hwpx", parse_hwp_rhwp),
                                ("pyhwp hwp5txt", parse_hwp_pyhwp)):
        try:
            text = convert_hwp(path)
        except Exception as exc:
            errors.append(f"{engine}: {exc}")
            print(f"[INFO] {errors[-1]}", file=sys.stderr)
            continue
        if text.strip():
            return text, engine
        errors.append(f"{engine}: no text")
    raise ParseError(" / ".join(errors))


# ---------------------------------------------------------------- helpers
def rows_to_markdown(rows):
    if not rows or not rows[0]:
        return ""
    width = max(len(r) for r in rows)
    clean = [[re.sub(r"\s+", " ", str(c)).strip() if c is not None else "" for c in r]
             + [""] * (width - len(r)) for r in rows]
    lines = ["| " + " | ".join(clean[0]) + " |", "| " + " | ".join(["---"] * width) + " |"]
    lines += ["| " + " | ".join(r) + " |" for r in clean[1:]]
    return "\n".join(lines)


def postprocess(text):
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text.replace("\f", "\n\n"))
    text = re.sub(r"[^\S\n]{2,}", " ", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def front_matter(source, engine, chars, chunk=None, total=None):
    lines = ["---", f"source: {source}", f"engine: {engine}",
             f"parsed_at: {datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ}", f"char_count: {chars}"]
    if chunk is not None:
        lines += [f"chunk: {chunk}", f"total_chunks: {total}"]
    return "\n".join(lines + ["---", ""])


def split_chunks(text, size):
    """Split at headings, then at paragraphs when a section is too long."""
    sections = [s for s in re.split(r"(?m)^(?=#{1,6}\s)", text) if s.strip()]
    chunks, current = [], ""
    for sec in sections:
        if current and len(current) + len(sec) > size:
            chunks.append(current.strip())
            current = sec
        else:
            current += sec
    if current.strip():
        chunks.append(current.strip())
    final = []
    for chunk in chunks:
        if len(chunk) <= size * CHUNK_OVERFLOW_RATIO:
            final.append(chunk)
            continue
        part = ""
        for para in chunk.split("\n\n"):
            if part and len(part) + len(para) > size:
                final.append(part.strip())
                part = para
            else:
                part = f"{part}\n\n{para}" if part else para
        if part.strip():
            final.append(part.strip())
    return final or [text]


def convert(path):
    """Return (markdown, engine, tables_markdown_or_None)."""
    ext = path.suffix.lower()
    if ext == ".pdf":
        text = parse_markitdown(path)
        try:
            tables = parse_pdf_tables(path)
        except Exception as exc:
            print(f"[WARN] table extraction failed: {exc}", file=sys.stderr)
            tables = None
        return text, "markitdown + pdfplumber", tables
    if ext == ".hwpx":
        text, engine = parse_hwpx(path)
        return text, engine, None
    if ext == ".hwp":
        text, engine = parse_hwp(path)
        return text, engine, None
    if ext in MARKITDOWN_EXTENSIONS:
        return parse_markitdown(path), "markitdown", None
    raise ParseError(f"unsupported extension '{ext}'. Supported: .pdf .hwp .hwpx "
                     + " ".join(sorted(MARKITDOWN_EXTENSIONS))
                     + " (convert .doc/.ppt to .docx/.pptx first)")


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input")
    parser.add_argument("output", help="output .md file, or a directory with --chunk")
    parser.add_argument("--chunk", action="store_true")
    parser.add_argument("--chunk-size", type=int, default=CHUNK_SIZE_DEFAULT)
    args = parser.parse_args()

    source = Path(args.input)
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", args.input) or not source.is_file():
        print(f"[ERROR] local file not found: {args.input}", file=sys.stderr)
        sys.exit(1)
    try:
        raw, engine, tables = convert(source)
    except ParseError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        print(f"[ERROR] conversion failed ({type(exc).__name__}): {exc}", file=sys.stderr)
        sys.exit(1)

    text = postprocess(raw)
    print(f"[INFO] {source.name} | engine: {engine} | characters: {len(text):,}")
    if not text:
        print("[WARN] no text extracted (scanned image PDF needs OCR first)", file=sys.stderr)

    out = Path(args.output)
    if args.chunk:
        out.mkdir(parents=True, exist_ok=True)
        chunks = split_chunks(text, args.chunk_size)
        for i, chunk in enumerate(chunks, 1):
            (out / f"{source.stem}_chunk_{i:03d}.md").write_text(
                front_matter(source.name, engine, len(chunk), i, len(chunks)) + "\n" + chunk,
                encoding="utf-8")
        print(f"[INFO] {len(chunks)} chunks written to {out}")
        table_dir = out
    else:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(front_matter(source.name, engine, len(text)) + "\n" + text,
                       encoding="utf-8")
        print(f"[INFO] written: {out}")
        table_dir = out.parent
    if tables:
        table_path = table_dir / f"{source.stem}_tables.md"
        table_path.write_text(front_matter(source.name, "pdfplumber", len(tables)) + "\n" + tables,
                              encoding="utf-8")
        print(f"[INFO] tables written: {table_path}")
    elif source.suffix.lower() == ".pdf":
        print("[INFO] no tables detected in PDF")


if __name__ == "__main__":
    main()
