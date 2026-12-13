#!/usr/bin/env python3
"""digest input extraction script

Detects the type of one input, converts it to a markdown file, and prints a JSON summary

Processing path by input type
    Web address (http, https)  fetched with httpx; web pages go to trafilatura, files go to the file path
    Caption file (.srt, .vtt)  timing lines, markup tags, and consecutive duplicate lines removed
    Audio and video files      local transcription with faster-whisper (ffmpeg first, PyAV decoding if absent)
    Documents                  PDF via markitdown and pdfplumber, HWPX and HWP via python-hwpx and python-hwpx-automation (HWP falls back to rhwp, pyhwp, and olefile in that order), others via markitdown

Notice for the HWP fallback parser (parse_hwp_olefile)
    본 제품은 한컴의 HWP 문서 파일(.hwp) 공개 문서를 참고하여 개발하였습니다.
    (This product was developed with reference to the HWP document file (.hwp) specification published by Hancom.)

Examples
    python extract.py report.pdf
    python extract.py "https://example.com/news/123" --max-chars 50000
    python extract.py meeting.m4a --probe
    python extract.py meeting.m4a --model small --language ko
    python extract.py lecture.vtt --start 00:10:00 --end 00:25:00
    python extract.py --bundle
    python extract.py --clean
"""

import argparse
import hashlib
import html
import importlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import traceback
import zipfile
import zlib
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

# ── Settings ─────────────────────────────────────────────────
WORK_DIR = Path(os.environ.get("DIGEST_WORK_DIR", "digest_work"))
DOWNLOAD_SUBDIR = "downloads"
ACCEPT_LANGUAGE = os.environ.get(
    "DIGEST_ACCEPT_LANGUAGE", "en-US,en;q=0.9"
)
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
DEFAULT_TIMEOUT_SEC = 15
DEFAULT_CHUNK_SIZE = 2000
DEFAULT_MODEL = "tiny"
DEFAULT_BEAM_SIZE = 5
DEFAULT_BUNDLE_NAME = "digest_documents.zip"

# Parameters (millions) and relative speed (vs large) per Whisper model, as published in the OpenAI Whisper repository
# --probe uses them to turn the measured time of the probe model into a time range for every other model
#   lower bound: relative speed ratio. Measured on GPU, so on a CPU it gives the shortest expected time
#   upper bound: parameter ratio. Assumes CPU compute grows with model size, so it gives the longest expected time
MODEL_PARAMS_M = {"tiny": 39, "base": 74, "small": 244, "medium": 769, "large-v3": 1550}
MODEL_RELATIVE_SPEED = {"tiny": 10, "base": 7, "small": 4, "medium": 2, "large-v3": 1}
MODEL_CHOICES = list(MODEL_PARAMS_M)
PROBE_MODEL = "tiny"         # fastest model to download and run, used to measure machine speed
PROBE_SAMPLE_SEC = 60        # two Whisper windows (30 s each); shorter samples measure less steadily
# Automatic language detection checks only the first 30 s by default, so silence at the start leads to a wrong language
# Detection moves on 30 s at a time until a window passes probability 0.5; this is the maximum number of windows (first 5 minutes)
LANGUAGE_DETECTION_SEGMENTS = 10

# Named thresholds used across the script
CHUNK_OVERFLOW_RATIO = 1.5   # heading chunks larger than 1.5x the target are split again by paragraph
MIN_WEB_TEXT_CHARS = 50      # shorter trafilatura output counts as a failure and triggers the fallback extractor
MIN_DOC_TEXT_CHARS = 10      # shorter document text is treated as an image-based document
SAMPLE_RATE = 16000          # Whisper input format (16 kHz mono)
FFMPEG_TIMEOUT_SEC = 600
# The PyAV decoder in faster-whisper 1.2.1 passes av.open the metadata_errors argument that PyAV 19 removed
PYAV_PIP_SPEC = '"av<19"'
# Supported range of python-hwpx and python-hwpx-automation (lower bound inclusive, upper bound exclusive).
# Both packages remove public names only at a major boundary, so the upper bound is the next major. The lower bound is the version this script was verified with
HWPX_VERSION_RANGE = ("7.3.1", "8")
HWPX_AUTOMATION_VERSION_RANGE = ("8.3.1", "9")
HWPX_PIP_SPEC = '"python-hwpx>={},<{}" "python-hwpx-automation>={},<{}"'.format(
    *HWPX_VERSION_RANGE, *HWPX_AUTOMATION_VERSION_RANGE)
HWPX_FALLBACK_NOTE = "tables may not come out as Markdown tables"
HWP5TXT_TIMEOUT_SEC = 60
# HWP -> HWPX conversion command of rhwp (https://github.com/edwardkim/rhwp). rhwp command names can change, so
# if this name is missing in the current version, find the command with the same function in `rhwp --help` and replace it (checked with v0.9.2)
RHWP_HWPX_COMMAND = "export-hwpx"
RHWP_TIMEOUT_SEC = 300
TRUNCATION_MARK = "\n\n[... truncated ...]"

# HWP 5.0 record layout (per the public HWP document file format 5.0 specification)
HWPTAG_PARA_TEXT = 67        # HWPTAG_BEGIN(0x10) + 51
HWP_EXTENDED_SIZE = 0xFFF    # when the size field holds this value, the next 4 bytes carry the real size
HWP_COMPRESS_OFFSET = 36     # FileHeader attribute field offset, bit 0 marks compression

# ── Extension groups ─────────────────────────────────────────
CAPTION_EXTS = {".srt", ".vtt"}
MEDIA_EXTS = {
    ".ogg", ".opus", ".m4a", ".aac", ".mp3", ".wav", ".flac",
    ".wma", ".webm", ".amr", ".mp4", ".mkv", ".avi", ".mov",
}
MARKITDOWN_EXTS = {
    ".docx", ".pptx", ".xlsx", ".xls", ".csv", ".json", ".xml",
    ".html", ".htm", ".txt", ".md", ".epub", ".jpg", ".jpeg", ".png", ".zip",
}
DOCUMENT_EXTS = MARKITDOWN_EXTS | {".pdf", ".hwpx", ".hwp"}
DOWNLOAD_ONLY_EXTS = {".doc", ".ppt"}  # legacy formats with no text extraction engine
SUPPORTED_EXTS = CAPTION_EXTS | MEDIA_EXTS | DOCUMENT_EXTS

MIME_TO_EXT = {
    "application/pdf": ".pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
    "application/msword": ".doc",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": ".xlsx",
    "application/vnd.ms-excel": ".xls",
    "application/vnd.openxmlformats-officedocument.presentationml.presentation": ".pptx",
    "application/vnd.ms-powerpoint": ".ppt",
    "text/csv": ".csv",
    "application/zip": ".zip",
    "application/x-hwp": ".hwp",
    "application/haansofthwp": ".hwp",
    "application/vnd.hancom.hwpx": ".hwpx",
    "application/x-subrip": ".srt",
    "text/vtt": ".vtt",
    "audio/mpeg": ".mp3",
    "audio/mp4": ".m4a",
    "audio/wav": ".wav",
    "audio/ogg": ".ogg",
    "video/mp4": ".mp4",
}


# ── Common utilities ─────────────────────────────────────────
class MissingDependency(Exception):
    """A required package is missing. Kept as its own exception so the install command reaches the user unchanged"""


def require(module_name, pip_spec):
    try:
        return importlib.import_module(module_name)
    except ImportError as exc:
        raise MissingDependency(pip_spec) from exc


def truncate(text, max_chars):
    if max_chars > 0 and len(text) > max_chars:
        return text[:max_chars] + TRUNCATION_MARK, True
    return text, False


def unique_path(directory, filename):
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / filename
    stem, suffix, n = path.stem, path.suffix, 1
    while path.exists():
        path = directory / f"{stem}_{n}{suffix}"
        n += 1
    return path


def write_markdown(path, meta, body):
    """Write YAML front matter and body. Values are JSON-quoted so special characters do not break the YAML"""
    lines = ["---"]
    for key, value in meta.items():
        if value is None:
            continue
        lines.append(f"{key}: {json.dumps(value, ensure_ascii=False)}")
    lines.append("---")
    path.write_text("\n".join(lines) + "\n\n" + body, encoding="utf-8")


def now_utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def postprocess(text):
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text or "")
    text = re.sub(r"[^\S\n]{2,}", " ", text)
    text = text.replace("\f", "\n\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def format_duration(seconds):
    h, m, s = int(seconds // 3600), int(seconds % 3600 // 60), int(seconds % 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def parse_time_arg(value):
    """Convert '600', '10:00', '00:10:00', or '00:10:00.5' to seconds"""
    if value is None:
        return None
    parts = [float(p) for p in value.replace(",", ".").split(":")]
    seconds = 0.0
    for part in parts:
        seconds = seconds * 60 + part
    return seconds


# ── Table conversion ─────────────────────────────────────────
def build_md_table(rows):
    if not rows:
        return ""
    width = len(rows[0])
    header = "| " + " | ".join(rows[0]) + " |"
    divider = "| " + " | ".join(["---"] * width) + " |"
    body = ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return "\n".join([header, divider] + body)


def rows_to_md(rows):
    if not rows or not rows[0]:
        return ""
    width = max(len(r) for r in rows)
    cells = [
        [re.sub(r"\s+", " ", (c or "")).strip() for c in r] + [""] * (width - len(r))
        for r in rows
    ]
    return build_md_table(cells)


def chunk_by_heading(text, size):
    """Group by headings (#), then split to the target size. Oversized chunks are split again by paragraph"""
    pattern = re.compile(r"^(#{1,6}\s)", re.MULTILINE)
    parts = pattern.split(text)
    sections, i = [], 0
    while i < len(parts):
        if pattern.match(parts[i]) and i + 1 < len(parts):
            sections.append(parts[i] + parts[i + 1])
            i += 2
        else:
            if parts[i].strip():
                sections.append(parts[i])
            i += 1
    chunks, current = [], ""
    for section in sections:
        if len(current) + len(section) > size and current.strip():
            chunks.append(current.strip())
            current = section
        else:
            current = current + "\n\n" + section if current else section
    if current.strip():
        chunks.append(current.strip())
    final = []
    for chunk in chunks:
        if len(chunk) <= size * CHUNK_OVERFLOW_RATIO:
            final.append(chunk)
            continue
        sub = ""
        for para in chunk.split("\n\n"):
            if len(sub) + len(para) > size and sub.strip():
                final.append(sub.strip())
                sub = para
            else:
                sub = sub + "\n\n" + para if sub else para
        if sub.strip():
            final.append(sub.strip())
    return final or [text]


# ── Document parsing ─────────────────────────────────────────
def parse_markitdown(path):
    markitdown = require("markitdown", "markitdown[pdf,docx,pptx,xlsx,xls]")
    converter = markitdown.MarkItDown(enable_plugins=False)
    return converter.convert(str(path)).text_content or ""


def extract_pdf_tables(path):
    """Convert tables on each page to markdown with pdfplumber. Returns None when there are no tables"""
    pdfplumber = require("pdfplumber", "pdfplumber")
    blocks = []
    with pdfplumber.open(str(path)) as pdf:
        for page_no, page in enumerate(pdf.pages, 1):
            for table_no, table in enumerate(page.extract_tables(), 1):
                md = rows_to_md(table)
                if md:
                    blocks.append(f"### Page {page_no} Table {table_no}\n\n{md}")
    return "\n\n".join(blocks) if blocks else None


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


def parse_hwpx(path):
    """Try to_markdown, then TextExtractor, then direct XML parsing"""
    require("hwpx", HWPX_PIP_SPEC)
    try:
        return hwpx_to_markdown(path), "python-hwpx-automation/to_markdown", []
    except Exception as exc:
        first_error = exc
    try:
        from hwpx.tools.text_extractor import TextExtractor
        with TextExtractor(str(path)) as extractor:
            text = extractor.extract_text(
                paragraph_separator="\n\n", skip_empty=True, include_nested=True,
                object_behavior="skip", preserve_breaks=True,
            )
        engine = "python-hwpx/TextExtractor"
    except Exception as exc:
        print(f"[INFO] TextExtractor failed: {exc}", file=sys.stderr)
        text, engine = parse_hwpx_xml(path), "beautifulsoup/xml"
    print(f"[WARN] converted with {engine} (first choice to_markdown failed: {first_error}). {HWPX_FALLBACK_NOTE}", file=sys.stderr)
    return text, engine, ["hwpx_table_fallback"]


def parse_hwpx_xml(path):
    bs4 = require("bs4", "beautifulsoup4 lxml")
    texts, tables = [], []
    with zipfile.ZipFile(path) as zf:
        sections = sorted(
            n for n in zf.namelist() if n.startswith("Contents/section") and n.endswith(".xml")
        )
        for name in sections:
            soup = bs4.BeautifulSoup(zf.read(name).decode("utf-8"), "lxml-xml")
            for para in soup.find_all("hp:p"):
                text = para.get_text(strip=True)
                if text:
                    texts.append(text)
            for tbl in soup.find_all("hp:tbl"):
                rows = [[c.get_text(strip=True) for c in r.find_all("hp:tc")] for r in tbl.find_all("hp:tr")]
                if rows:
                    tables.append(rows_to_md(rows))
    return "\n\n".join(texts + tables)


def find_rhwp():
    """rhwp on PATH, otherwise rhwp in the folder where cargo install places executables"""
    found = shutil.which("rhwp")
    if found:
        return found
    roots = (os.environ.get("CARGO_INSTALL_ROOT"), os.environ.get("CARGO_HOME"), os.path.expanduser("~/.cargo"))
    for cand in (Path(root) / "bin" / name for root in roots if root for name in ("rhwp", "rhwp.exe")):
        if cand.is_file() and os.access(cand, os.X_OK):
            return str(cand)
    return None


def parse_hwp_rhwp(path):
    """Convert HWP to HWPX with rhwp, then process it in the HWPX conversion order. Tables come out as Markdown tables"""
    rhwp = find_rhwp()
    if not rhwp:
        raise RuntimeError("rhwp executable not found")
    with tempfile.TemporaryDirectory() as tmp:
        hwpx_path = Path(tmp) / (Path(path).stem + ".hwpx")
        result = subprocess.run([rhwp, RHWP_HWPX_COMMAND, str(path), str(hwpx_path)],
                                capture_output=True, text=True, timeout=RHWP_TIMEOUT_SEC)
        if result.returncode != 0 or not hwpx_path.exists():
            raise RuntimeError((result.stderr or result.stdout).strip()[-200:] or f"exit code {result.returncode}")
        text, _, warnings = parse_hwpx(hwpx_path)
    return text, "rhwp/export-hwpx", warnings


def parse_hwp(path):
    """Try to_markdown, rhwp HWPX conversion, pyhwp (hwp5txt), then olefile record parsing.
    python-hwpx can also open HWP 5.0 files, so try to_markdown first because it writes tables as Markdown tables"""
    try:
        return hwpx_to_markdown(path), "python-hwpx-automation/to_markdown", []
    except Exception as exc:
        print(f"[INFO] to_markdown failed: {exc}", file=sys.stderr)
    try:
        return parse_hwp_rhwp(path)
    except Exception as exc:
        print(f"[INFO] rhwp conversion failed: {exc}", file=sys.stderr)
    try:
        result = subprocess.run(
            ["hwp5txt", str(path)], capture_output=True, text=True, timeout=HWP5TXT_TIMEOUT_SEC,
        )
        if result.returncode != 0 or not result.stdout.strip():
            raise RuntimeError(result.stderr.strip()[:200] or "hwp5txt produced no output")
        return result.stdout, "pyhwp/hwp5txt", ["hwp_table_placeholder"]
    except Exception as exc:
        print(f"[INFO] pyhwp failed, using the olefile fallback: {exc}", file=sys.stderr)
        return parse_hwp_olefile(path), "olefile", ["hwp_olefile_fallback"]


def clean_hwp_text(text):
    # Control-character payloads inside paragraphs decode into stray CJK ideographs, so runs of 2+ ideographs are removed
    text = re.sub(r"[\x00-\x1f]", "", text)
    text = re.sub(r"[\u4E00-\u9FFF]{2,}", "", text)
    text = re.sub(
        r"[^\u0020-\u007E\uAC00-\uD7AF\u3131-\u318E\u2000-\u206F\u00A0-\u00FF"
        r"\u2010-\u2027\u2030-\u205E\u0100-\u024F\u2500-\u25FF·□■○●◦]+", "", text)
    text = re.sub(r"^[^a-zA-Z0-9\uAC00-\uD7AF\u3131-\u318E(□■○●◦\-]+", "", text)
    text = re.sub(r"[^a-zA-Z0-9\uAC00-\uD7AF\u3131-\u318E)□■○●◦.\-?!]+$", "", text)
    return text.strip()


def iter_hwp_para_texts(data):
    """Yield only paragraph text records from a BodyText record stream"""
    i, size = 0, len(data)
    while i + 4 <= size:
        header = struct.unpack_from("<I", data, i)[0]
        tag_id, rec_size = header & 0x3FF, (header >> 20) & 0xFFF
        i += 4
        if rec_size == HWP_EXTENDED_SIZE:
            if i + 4 > size:
                break
            rec_size = struct.unpack_from("<I", data, i)[0]
            i += 4
        if tag_id == HWPTAG_PARA_TEXT:
            yield data[i:min(i + rec_size, size)].decode("utf-16-le", errors="ignore")
        i += rec_size


def parse_hwp_olefile(path):
    olefile = require("olefile", "olefile")
    ole = olefile.OleFileIO(str(path))
    try:
        entries = ole.listdir()
        if ["FileHeader"] not in entries:
            raise ValueError("not a valid HWP file")
        compressed = (ole.openstream("FileHeader").read()[HWP_COMPRESS_OFFSET] & 1) == 1
        sections = sorted(
            (e[1] for e in entries if e[0] == "BodyText"),
            key=lambda name: int(name.replace("Section", "")),
        )
        texts = []
        for name in sections:
            data = ole.openstream(f"BodyText/{name}").read()
            if compressed:
                data = zlib.decompress(data, -15)
            for raw in iter_hwp_para_texts(data):
                text = clean_hwp_text(raw)
                if len(text) > 1:
                    texts.append(text)
        return "\n\n".join(texts)
    finally:
        ole.close()


def parse_document(path):
    """Returns: (text, engine name, table markdown or None, warning list)"""
    ext = path.suffix.lower()
    if ext == ".pdf":
        text = parse_markitdown(path)
        return text, "markitdown", extract_pdf_tables(path), []
    if ext == ".hwpx":
        text, engine, warnings = parse_hwpx(path)
        return text, engine, None, warnings
    if ext == ".hwp":
        text, engine, warnings = parse_hwp(path)
        return text, engine, None, warnings
    return parse_markitdown(path), "markitdown", None, []


# ── Caption parsing ──────────────────────────────────────────
TIMING_LINE = re.compile(r"^\s*([\d:.,]+)\s*-->\s*([\d:.,]+)")
INLINE_TAG = re.compile(r"<[^>]+>")


def parse_captions(path, start, end, timestamps):
    """Returns: (cleaned lines, number of cues used). A line equal to the previous line is skipped, which removes rolling repeats in auto-generated captions"""
    raw = path.read_text(encoding="utf-8-sig", errors="replace").replace("\r\n", "\n")
    lines, last, cues = [], None, 0
    for block in re.split(r"\n\s*\n", raw):
        rows = block.strip().split("\n")
        timing_idx = next((k for k, r in enumerate(rows) if TIMING_LINE.match(r)), None)
        if timing_idx is None:
            continue  # WEBVTT header, NOTE, STYLE, or index-only block
        cue_start = parse_time_arg(TIMING_LINE.match(rows[timing_idx]).group(1))
        if (start is not None and cue_start < start) or (end is not None and cue_start >= end):
            continue
        cues += 1
        for row in rows[timing_idx + 1:]:
            text = html.unescape(INLINE_TAG.sub("", row)).strip()
            if not text or text == last:
                continue
            last = text
            lines.append(f"[{format_duration(cue_start)}] {text}" if timestamps else text)
    return lines, cues


# ── Transcription ────────────────────────────────────────────
def decode_audio(path):
    """Decode to 16 kHz mono PCM through an ffmpeg pipe when ffmpeg exists. Otherwise use the PyAV decoder bundled with faster-whisper"""
    np = require("numpy", "numpy")
    if shutil.which("ffmpeg"):
        cmd = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(path),
            "-f", "f32le", "-ar", str(SAMPLE_RATE), "-ac", "1", "-",
        ]
        result = subprocess.run(cmd, capture_output=True, timeout=FFMPEG_TIMEOUT_SEC)
        if result.returncode != 0:
            raise RuntimeError(
                "ffmpeg decoding failed: " + result.stderr.decode("utf-8", errors="replace")[:500]
            )
        audio, decoder = np.frombuffer(result.stdout, dtype=np.float32), "ffmpeg"
    else:
        require("faster_whisper", f"faster-whisper {PYAV_PIP_SPEC}")
        from faster_whisper.audio import decode_audio as pyav_decode
        audio, decoder = pyav_decode(str(path), sampling_rate=SAMPLE_RATE), "pyav"
    if len(audio) == 0:
        raise RuntimeError("decoded audio is empty (damaged file or no audio track)")
    return audio, decoder


def load_target_audio(path, start, end):
    """Decode, then return only the --start to --end range"""
    audio, decoder = decode_audio(path)
    full_duration = len(audio) / SAMPLE_RATE
    first = int((start or 0.0) * SAMPLE_RATE)
    last = int(end * SAMPLE_RATE) if end is not None else len(audio)
    print(f"[DECODE] {path.name} {format_duration(full_duration)} ({decoder})", file=sys.stderr)
    target = audio[first:last]
    if len(target) == 0:
        raise RuntimeError("the processing range is empty (check --start and --end)")
    return target, full_duration, decoder


def load_whisper(model_size):
    require("faster_whisper", "faster-whisper")
    from faster_whisper import WhisperModel
    return WhisperModel(model_size, device="cpu", compute_type="int8")


def run_whisper(model, audio, language, beam_size):
    """faster-whisper yields segments lazily, so the transcription only finishes once they are listed"""
    options = {"beam_size": beam_size}
    if language:
        options["language"] = language
    else:
        options["language_detection_segments"] = LANGUAGE_DETECTION_SEGMENTS
    segments, info = model.transcribe(audio, **options)
    return list(segments), info


def transcribe(path, model_size, language, beam_size, start, end, timestamps):
    audio, full_duration, decoder = load_target_audio(path, start, end)
    segments, info = run_whisper(load_whisper(model_size), audio, language, beam_size)
    offset = start or 0.0

    lines = []
    for seg in segments:
        text = seg.text.strip()
        if text:
            lines.append(f"[{format_duration(offset + seg.start)}] {text}" if timestamps else text)
    meta = {
        "duration": format_duration(full_duration),
        "language": info.language,
        "language_probability": round(info.language_probability, 2),
        "model": model_size,
        "decoder": decoder,
    }
    return lines, meta


def middle_sample(audio):
    """Cut the probe sample from the middle of the range to avoid silence and small talk at the edges"""
    size = min(len(audio), PROBE_SAMPLE_SEC * SAMPLE_RATE)
    first = (len(audio) - size) // 2
    return audio[first:first + size]


def estimate_ranges(probe_model_sec):
    """Scale the probe model's expected time by model size ratios and return a time range per model"""
    speed, params = MODEL_RELATIVE_SPEED[PROBE_MODEL], MODEL_PARAMS_M[PROBE_MODEL]
    return {
        model: {
            "min": format_duration(probe_model_sec * speed / MODEL_RELATIVE_SPEED[model]),
            "max": format_duration(probe_model_sec * MODEL_PARAMS_M[model] / params),
        }
        for model in MODEL_CHOICES
    }


def describe_machine():
    """CPU cores and total memory for the model choice guide. Memory is null on Windows, which lacks sysconf"""
    try:
        memory_gb = round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1024 ** 3, 1)
    except (AttributeError, ValueError, OSError):
        memory_gb = None
    return {"cpu_count": os.cpu_count(), "memory_gb": memory_gb}


def probe_media(path, language, beam_size, start, end):
    """Transcribe a sample with the probe model to measure machine speed, then estimate each model's time"""
    audio, full_duration, decoder = load_target_audio(path, start, end)
    target_sec = len(audio) / SAMPLE_RATE
    sample = middle_sample(audio)
    sample_sec = len(sample) / SAMPLE_RATE
    model = load_whisper(PROBE_MODEL)
    began = time.perf_counter()  # model download and load time stay out of the measurement
    _, info = run_whisper(model, sample, language, beam_size)
    realtime_factor = (time.perf_counter() - began) / sample_sec
    return {
        "duration": format_duration(full_duration),
        "target_duration": format_duration(target_sec),
        "probe_model": PROBE_MODEL,
        "sample_sec": round(sample_sec),
        "realtime_factor": round(realtime_factor, 3),
        "language": info.language,
        "language_probability": round(info.language_probability, 2),
        "decoder": decoder,
        **describe_machine(),
        "estimates": estimate_ranges(target_sec * realtime_factor),
    }


# ── Web fetching ─────────────────────────────────────────────
class HtmlTextExtractor(HTMLParser):
    """Simple text extractor used when trafilatura fails"""
    SKIP = frozenset({"script", "style", "nav", "header", "footer", "noscript", "svg", "iframe"})
    BLOCK = frozenset({
        "p", "div", "h1", "h2", "h3", "h4", "h5", "h6", "li", "tr", "br", "article", "section",
    })

    def __init__(self):
        super().__init__()
        self.parts, self.skip, self.title, self.in_title = [], 0, "", False

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        if tag == "title":
            self.in_title = True
        if tag in self.BLOCK and self.parts and self.parts[-1] != "\n":
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self.skip = max(0, self.skip - 1)
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data.strip()
        if self.skip == 0 and data.strip():
            self.parts.append(data.strip())

    def text(self):
        raw = " ".join(self.parts)
        return re.sub(r"\n\s*\n+", "\n\n", re.sub(r" {2,}", " ", raw)).strip()


def detect_remote_ext(url, content_type):
    mime = content_type.lower().split(";")[0].strip()
    if mime in MIME_TO_EXT:
        return MIME_TO_EXT[mime]
    url_path = unquote(urlparse(url).path).lower()
    for ext in sorted(SUPPORTED_EXTS | DOWNLOAD_ONLY_EXTS, key=len, reverse=True):
        if url_path.endswith(ext) and ext not in {".html", ".htm"}:
            return ext
    return None


def filename_from_url(url, ext):
    base = Path(unquote(urlparse(url).path)).name
    if not base:
        return f"document_{hashlib.md5(url.encode()).hexdigest()[:8]}{ext}"
    return base if base.lower().endswith(ext) else base + ext


def extract_web_page(page_html, url):
    trafilatura = require("trafilatura", "trafilatura")
    fallback = HtmlTextExtractor()
    try:
        fallback.feed(page_html)
    except Exception:
        pass
    text, engine = None, "trafilatura"
    try:
        text = trafilatura.extract(
            page_html, include_comments=False, include_tables=True, output_format="txt"
        )
    except Exception:
        text = None
    if not text or len(text.strip()) <= MIN_WEB_TEXT_CHARS:
        text, engine = fallback.text(), "htmlparser_fallback"
    meta = {"title": fallback.title}
    try:
        found = trafilatura.extract_metadata(page_html, default_url=url)
        if found:
            meta.update({
                "title": found.title or fallback.title,
                "author": found.author,
                "date": found.date,
                "site": found.sitename,
            })
    except Exception:
        pass
    return text, engine, meta


def handle_url(url, args):
    httpx = require("httpx", "httpx")
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": ACCEPT_LANGUAGE,
    }
    if detect_remote_ext(url, "") is not None:
        headers["Accept"] = "*/*"
    resp = httpx.get(url, headers=headers, timeout=args.timeout, follow_redirects=True)
    resp.raise_for_status()
    final_url, content_type = str(resp.url), resp.headers.get("content-type", "")
    ext = detect_remote_ext(final_url, content_type)

    if ext is not None:
        filename = filename_from_url(final_url, ext)
        if args.download:
            local = unique_path(args.out_dir / DOWNLOAD_SUBDIR, filename)
            local.write_bytes(resp.content)
            print(f"[DOWNLOAD] {local} ({len(resp.content):,} bytes)", file=sys.stderr)
            result = process_file(local, args, source=final_url)
            result["download_path"] = str(local)
            return result
        with tempfile.TemporaryDirectory() as tmp:
            local = Path(tmp) / filename
            local.write_bytes(resp.content)
            return process_file(local, args, source=final_url)

    mime = content_type.lower().split(";")[0].strip()
    if "text/html" not in mime and "application/xhtml" not in mime:
        return {"source": final_url, "kind": "unsupported", "content_type": content_type,
                "warnings": ["unsupported_content_type"]}

    text, engine, meta = extract_web_page(resp.text, final_url)
    text, truncated = truncate(postprocess(text), args.max_chars)
    out = unique_path(args.out_dir, f"web_{hashlib.md5(final_url.encode()).hexdigest()[:8]}.md")
    write_markdown(out, {"source": final_url, **meta, "engine": engine,
                         "fetched_at": now_utc(), "char_count": len(text)}, text)
    return {"source": final_url, "kind": "web", "engine": engine, "output_path": str(out),
            "char_count": len(text), "truncated": truncated, **meta}


# ── File processing ──────────────────────────────────────────
def process_file(path, args, source=None):
    source = source or str(path)
    ext = path.suffix.lower()
    base = {"source": source, "format": ext.lstrip("."), "warnings": []}

    if ext in DOWNLOAD_ONLY_EXTS or ext not in SUPPORTED_EXTS:
        return {**base, "kind": "unsupported", "warnings": ["unsupported_extract"]}

    if ext in CAPTION_EXTS:
        lines, cues = parse_captions(path, args.start, args.end, args.timestamps)
        text, truncated = truncate("\n".join(lines), args.max_chars)
        out = unique_path(args.out_dir, f"{path.stem}_captions.md")
        write_markdown(out, {"source": source, "format": base["format"], "engine": "caption_cleaner",
                             "cue_count": cues, "parsed_at": now_utc(), "char_count": len(text)}, text)
        return {**base, "kind": "captions", "engine": "caption_cleaner", "output_path": str(out),
                "cue_count": cues, "char_count": len(text), "truncated": truncated}

    if ext in MEDIA_EXTS and args.probe:
        return {**base, "kind": "media_probe",
                **probe_media(path, args.language, args.beam_size, args.start, args.end)}

    if ext in MEDIA_EXTS:
        lines, meta = transcribe(path, args.model, args.language, args.beam_size,
                                 args.start, args.end, args.timestamps)
        text, truncated = truncate("\n".join(lines), args.max_chars)
        out = unique_path(args.out_dir, f"{path.stem}_transcript.md")
        write_markdown(out, {"source": source, "format": base["format"], "engine": "faster-whisper",
                             **meta, "parsed_at": now_utc(), "char_count": len(text)}, text)
        return {**base, "kind": "media", "engine": "faster-whisper", "output_path": str(out),
                "char_count": len(text), "truncated": truncated, **meta}

    text, engine, tables_md, warnings = parse_document(path)
    text = postprocess(text)
    if len(text) < MIN_DOC_TEXT_CHARS:
        warnings.append("text_empty")
    result = {**base, "kind": "document", "engine": engine, "warnings": warnings}

    if args.chunk:
        chunk_dir = args.out_dir / f"{path.stem}_chunks"
        chunk_dir.mkdir(parents=True, exist_ok=True)
        chunks = chunk_by_heading(text, args.chunk_size)
        paths = []
        for idx, chunk in enumerate(chunks, 1):
            out = chunk_dir / f"{path.stem}_chunk_{idx:03d}.md"
            write_markdown(out, {"source": source, "format": base["format"], "engine": engine,
                                 "parsed_at": now_utc(), "char_count": len(chunk),
                                 "chunk": idx, "total_chunks": len(chunks)}, chunk)
            paths.append(str(out))
        result.update({"chunk_paths": paths, "char_count": len(text), "truncated": False})
    else:
        text, truncated = truncate(text, args.max_chars)
        out = unique_path(args.out_dir, f"{path.stem}_parsed.md")
        write_markdown(out, {"source": source, "format": base["format"], "engine": engine,
                             "parsed_at": now_utc(), "char_count": len(text)}, text)
        result.update({"output_path": str(out), "char_count": len(text), "truncated": truncated})

    if tables_md:
        out = unique_path(args.out_dir, f"{path.stem}_tables.md")
        write_markdown(out, {"source": source, "format": base["format"], "engine": "pdfplumber",
                             "parsed_at": now_utc(), "char_count": len(tables_md)}, tables_md)
        result["tables_path"] = str(out)
    return result


# ── Download management ──────────────────────────────────────
def list_downloads(out_dir):
    folder = out_dir / DOWNLOAD_SUBDIR
    return [f for f in folder.glob("*") if f.is_file()] if folder.exists() else []


def bundle_downloads(out_dir, zip_name):
    files = list_downloads(out_dir)
    if not files:
        return {"bundled": False, "reason": "no downloaded files", "file_count": 0}
    zip_path = unique_path(out_dir, zip_name)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in files:
            zf.write(f, f.name)
    return {"bundled": True, "zip_path": str(zip_path), "file_count": len(files),
            "zip_bytes": zip_path.stat().st_size}


def clean_downloads(out_dir):
    files = list_downloads(out_dir)
    for f in files:
        f.unlink()
    return {"cleaned": True, "files_removed": len(files)}


# ── Command line ─────────────────────────────────────────────
def build_parser():
    ap = argparse.ArgumentParser(description="digest input extraction")
    ap.add_argument("source", nargs="?", help="file path or http(s) address")
    ap.add_argument("--out-dir", type=Path, default=WORK_DIR, help="output folder")
    ap.add_argument("--max-chars", type=int, default=0, help="maximum characters of body text (0 means no limit)")
    ap.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT_SEC, help="web request timeout in seconds")
    ap.add_argument("--download", action="store_true", help="keep the original file of a web address in the downloads folder")
    ap.add_argument("--chunk", action="store_true", help="split documents into heading-based chunk files")
    ap.add_argument("--chunk-size", type=int, default=DEFAULT_CHUNK_SIZE, help="target characters per chunk")
    ap.add_argument("--start", help="start time for captions and audio (e.g. 00:10:00)")
    ap.add_argument("--end", help="end time for captions and audio (e.g. 00:25:00)")
    ap.add_argument("--timestamps", action="store_true", help="prefix caption and transcript lines with a time")
    ap.add_argument("--probe", action="store_true", help="estimate transcription time per model from a sample transcription (audio and video only)")
    ap.add_argument("--model", default=DEFAULT_MODEL, choices=MODEL_CHOICES, help="Whisper model size")
    ap.add_argument("--language", default=None, help="audio language code (e.g. ko, en). Detected automatically when omitted")
    ap.add_argument("--beam-size", type=int, default=DEFAULT_BEAM_SIZE, help="beam search size")
    ap.add_argument("--bundle", nargs="?", const=DEFAULT_BUNDLE_NAME, help="bundle files in the downloads folder into one ZIP")
    ap.add_argument("--clean", action="store_true", help="delete files in the downloads folder")
    return ap


def main():
    ap = build_parser()
    args = ap.parse_args()
    args.start, args.end = parse_time_arg(args.start), parse_time_arg(args.end)
    try:
        if args.clean:
            output = clean_downloads(args.out_dir)
        elif args.bundle:
            output = bundle_downloads(args.out_dir, args.bundle)
        elif not args.source:
            ap.error("one of source, --bundle, or --clean is required")
        elif re.match(r"^https?://", args.source, re.IGNORECASE):
            output = handle_url(args.source, args)
        else:
            path = Path(args.source)
            if not path.exists():
                raise FileNotFoundError(f"file not found: {path}")
            output = process_file(path, args)
        print(json.dumps(output, ensure_ascii=False, indent=2))
    except MissingDependency as exc:
        print(json.dumps({"error": "missing_dependency", "install": f"pip install {exc}"},
                         ensure_ascii=False, indent=2))
        sys.exit(2)
    except Exception as exc:
        message = str(exc)
        code = "encrypted" if re.search(r"password|encrypt", message, re.IGNORECASE) else "failed"
        status = getattr(getattr(exc, "response", None), "status_code", None)
        traceback.print_exc(file=sys.stderr)
        print(json.dumps({"error": code, "status_code": status, "detail": message[:500]},
                         ensure_ascii=False, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
