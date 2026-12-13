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
    .hwp              python-hwpx-automation to_markdown -> rhwp HWPX conversion, then the .hwpx path -> pyhwp hwp5txt
    .pdf .docx .xlsx .pptx .html .csv   markitdown (pip install "markitdown[pdf,docx,xlsx,pptx]")
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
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
HWP5TXT_TIMEOUT_SEC = 60
# HWP -> HWPX conversion command of rhwp (https://github.com/edwardkim/rhwp). rhwp command names can change, so if this
# name is missing in the current version, find the command with the same function in `rhwp --help` (checked with v0.9.2)
RHWP_HWPX_COMMAND = "export-hwpx"
RHWP_TIMEOUT_SEC = 300
# Folder where the rhwp setup steps in SKILL.md place the release binary; rhwp is found here even when it is not on PATH
RHWP_LOCAL_BIN = os.path.join(os.path.expanduser("~"), ".local", "bin")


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


def find_rhwp():
    """rhwp on PATH, otherwise rhwp in RHWP_LOCAL_BIN or in the folder where cargo install places executables."""
    found = shutil.which("rhwp")
    if found:
        return found
    roots = (os.environ.get("CARGO_INSTALL_ROOT"), os.environ.get("CARGO_HOME"), os.path.expanduser("~/.cargo"))
    folders = [RHWP_LOCAL_BIN] + [os.path.join(root, "bin") for root in roots if root]
    for cand in (os.path.join(folder, name) for folder in folders for name in ("rhwp", "rhwp.exe")):
        if os.path.isfile(cand) and os.access(cand, os.X_OK):
            return cand
    return None


def hwp_rhwp(path):
    """Convert HWP to HWPX with rhwp, then run the HWPX conversion. Tables come out as Markdown tables."""
    rhwp = find_rhwp()
    if not rhwp:
        raise RuntimeError("rhwp executable not found")
    with tempfile.TemporaryDirectory() as tmp:
        hwpx_path = os.path.join(tmp, os.path.splitext(os.path.basename(path))[0] + ".hwpx")
        result = subprocess.run([rhwp, RHWP_HWPX_COMMAND, path, hwpx_path],
                                capture_output=True, text=True, timeout=RHWP_TIMEOUT_SEC)
        if result.returncode != 0 or not os.path.exists(hwpx_path):
            raise RuntimeError((result.stderr or result.stdout).strip()[-200:] or f"exit code {result.returncode}")
        return hwpx_to_md(hwpx_path)


def hwp_pyhwp(path):
    """Run pyhwp's hwp5txt with the current Python so the same environment's pyhwp is used regardless of PATH."""
    # hwp5txt writes UTF-8 bytes, so decode as UTF-8 regardless of the OS default encoding
    cmd = [sys.executable, "-c", "import sys; from hwp5.hwp5txt import main; sys.exit(main())", path]
    result = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace",
                            timeout=HWP5TXT_TIMEOUT_SEC)
    if result.returncode != 0 or not result.stdout.strip():
        raise RuntimeError(result.stderr.strip()[-200:] or "hwp5txt produced no output")
    print("[WARN] converted with pyhwp hwp5txt; tables and figures are replaced by <표> and <그림>",
          file=sys.stderr)
    return result.stdout


def hwp_to_md(path):
    """Try to_markdown, rhwp HWPX conversion, then pyhwp.
    python-hwpx also opens HWP 5.0 files, so to_markdown comes first because it writes tables as Markdown tables."""
    errors = []
    for name, convert_hwp in (("to_markdown", hwpx_to_markdown), ("rhwp", hwp_rhwp), ("pyhwp", hwp_pyhwp)):
        try:
            text = convert_hwp(path)
        except Exception as exc:
            errors.append(f"{name}: {exc}")
            print(f"[INFO] {errors[-1]}", file=sys.stderr)
            continue
        if text.strip():
            return text
        errors.append(f"{name}: no text")
    return "[HWP was not converted (" + " / ".join(errors) + "). Save the file as HWPX or PDF and run again.]"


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
        return hwp_to_md(path)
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
