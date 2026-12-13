#!/usr/bin/env python3
"""Convert input documents (RFP, proposal, kickoff report, admin papers) to Markdown text.

Why this script exists: the plan is drafted from documents, and a language model reads
Markdown more reliably than binary office files. Use it when the environment cannot
read a file directly.

Usage:
    python to_md.py rfp.pdf proposal.hwpx -o inputs.md

Formats:
    .md .txt          read as is
    .hwpx             python-hwpx-automation to_markdown if installed, otherwise built-in XML text extraction
    .hwp              not converted; save the file as HWPX or PDF first
    .pdf .docx .xlsx .pptx .html .csv   markitdown (pip install "markitdown[pdf,docx,xlsx,pptx]")
"""
import argparse
import os
import shutil
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET

TEXT_TYPES = (".md", ".txt")
# Supported range of python-hwpx and python-hwpx-automation (lower bound inclusive, upper bound exclusive).
# Both packages remove public names only at a major boundary, so the upper bound is the next major.
# The lower bound is the version this script was verified with.
HWPX_VERSION_RANGE = ("7.3.1", "8")
HWPX_AUTOMATION_VERSION_RANGE = ("8.3.1", "9")
HWPX_PIP_SPEC = '"python-hwpx>={},<{}" "python-hwpx-automation>={},<{}"'.format(
    *HWPX_VERSION_RANGE, *HWPX_AUTOMATION_VERSION_RANGE)
HWPX_FALLBACK_NOTE = "tables may not come out as Markdown tables"
MARKITDOWN_TYPES = (".pdf", ".docx", ".xlsx", ".pptx", ".html", ".htm", ".csv")


def local(tag):
    """XML tag name without its namespace."""
    return tag.rsplit("}", 1)[-1]


def paragraph_text(p):
    return "".join(t.text or "" for t in p.iter() if local(t.tag) == "t").strip()


def table_lines(tbl):
    """Render an HWPX table as a Markdown table, one row per <tr>."""
    rows = []
    for tr in (e for e in tbl.iter() if local(e.tag) == "tr"):
        cells = []
        for tc in (e for e in tr if local(e.tag) == "tc"):
            text = " ".join(paragraph_text(p) for p in tc.iter() if local(p.tag) == "p")
            cells.append(text.replace("|", "/").strip())
        rows.append(cells)
    if not rows:
        return []
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    out = ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * width]
    out += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return out


def walk(node, out):
    """Emit paragraphs and tables in document order without repeating table text."""
    for child in node:
        name = local(child.tag)
        if name == "tbl":
            out.extend([""] + table_lines(child) + [""])
        elif name == "p":
            nested = [e for e in child.iter() if local(e.tag) == "tbl"]
            if nested:
                walk(child, out)
            else:
                text = paragraph_text(child)
                if text:
                    out.append(text)
        else:
            walk(child, out)


def hwpx_builtin(path):
    with zipfile.ZipFile(path) as z:
        sections = sorted(n for n in z.namelist()
                          if n.startswith("Contents/section") and n.endswith(".xml"))
        out = []
        for name in sections:
            walk(ET.fromstring(z.read(name)), out)
    return "\n".join(out)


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


def hwpx_to_md(path):
    try:
        return hwpx_to_markdown(path)
    except Exception as first:  # packages missing, outside the supported range, or conversion error
        print(f"[WARN] converted with built-in XML text extraction (first choice to_markdown failed: {first}); "
              f"{HWPX_FALLBACK_NOTE}", file=sys.stderr)
        return hwpx_builtin(path)


def markitdown_to_md(path):
    try:
        from markitdown import MarkItDown
    except ImportError:
        sys.exit('Install first: pip install "markitdown[pdf,docx,xlsx,pptx]"')
    return MarkItDown(enable_plugins=False).convert(path).text_content


def convert(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in TEXT_TYPES:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    if ext == ".hwpx":
        return hwpx_to_md(path)
    if ext == ".hwp":
        return "[HWP is not converted. Save the file as HWPX or PDF and run again.]"
    if ext in MARKITDOWN_TYPES:
        text = markitdown_to_md(path)
        if not text.strip() and ext == ".pdf":
            text = pdftotext(path)
        return text or "[No text extracted. The file may be a scan and need OCR.]"
    return f"[Unsupported file type: {ext}]"


def pdftotext(path):
    """Second try for PDFs whose embedded fonts the first reader cannot map."""
    if not shutil.which("pdftotext"):
        return ""
    result = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True)
    return result.stdout


def main():
    parser = argparse.ArgumentParser(description="Convert documents to Markdown.")
    parser.add_argument("files", nargs="+")
    parser.add_argument("-o", "--output", help="write all results into one Markdown file")
    args = parser.parse_args()
    parts = []
    for path in args.files:
        text = convert(path).strip()
        parts.append(f"<!-- source: {os.path.basename(path)} ({len(text)} chars) -->\n\n{text}\n")
    result = "\n".join(parts)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(result)
        print(f"OK {args.output}")
    else:
        print(result)


if __name__ == "__main__":
    main()
