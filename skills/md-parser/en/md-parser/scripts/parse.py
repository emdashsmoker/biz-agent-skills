#!/usr/bin/env python3
"""Converts one input to a Markdown file and prints a JSON summary of the result

Processing order by input type
    Web address (http, https)  fetched with httpx. Web pages: body extracted with trafilatura, simple HTML extraction on failure
                               File addresses: downloaded, then processed in the same order as a local file of that extension
    PDF                        markitdown (body) + pdfplumber (ruled tables, separate file only when tables exist)
    HWPX                       python-hwpx-automation to_markdown -> python-hwpx TextExtractor -> direct section XML reading
                               if shapes such as text boxes contain text, add the TextExtractor full text as a separate file
    HWP                        python-hwpx-automation to_markdown -> rhwp HWPX conversion, then the HWPX order -> pyhwp hwp5txt
    Captions (.srt, .vtt)      timing lines, style tags and consecutive duplicate lines removed
    Audio, video               local faster-whisper transcription (ffmpeg first, PyAV decoding when ffmpeg is missing)
    Other files                markitdown (markitdown also decides whether the format is supported)

Examples
    python parse.py report.pdf --out-dir parsed
    python parse.py report.pdf --chunk --chunk-size 2000
    python parse.py "https://example.com/news/123"
    python parse.py "https://example.com/files/plan.hwpx" --download
    python parse.py meeting.m4a --probe
    python parse.py meeting.m4a --model small --language en
    python parse.py lecture.vtt --start 00:10:00 --end 00:25:00
    python parse.py --bundle
    python parse.py --clean

본 제품은 한컴의 HWP 문서 파일(.hwp) 공개 문서를 참고하여 개발하였습니다.
(This product was developed with reference to the HWP document file (.hwp) specification published by Hancom.)
"""

import argparse
import hashlib
import html
import importlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
import zipfile
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
DEFAULT_OUT_DIR = "parsed"
DOWNLOAD_SUBDIR = "downloads"
DEFAULT_BUNDLE_NAME = "downloads.zip"
DEFAULT_TIMEOUT_SEC = 15
ACCEPT_LANGUAGE = "en-US,en;q=0.9"
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
DEFAULT_CHUNK_SIZE = 2000
# A chunk grouped by headings that exceeds this multiple of the target size is split again by paragraph
OVERSIZE_CHUNK_FACTOR = 1.5
# A trafilatura result of this many characters or fewer counts as a failed extraction, and the simple HTML extraction is used
MIN_WEB_TEXT_CHARS = 50
# A body shorter than this many characters is treated as a scanned document, a silent range and the like, with a text_empty warning
MIN_TEXT_CHARS = 10
TRUNCATION_MARK = "\n\n[... truncated ...]"
MARKITDOWN_PIP_SPEC = '"markitdown[pdf,docx,pptx,xlsx,xls,outlook]"'

HWP5TXT_TIMEOUT_SEC = 60
# pyhwp hwp5txt replaces tables and shapes with these strings and does not print their content
HWP5TXT_PLACEHOLDERS = ("<표>", "<그림>")
# HWP -> HWPX conversion command of rhwp (https://github.com/edwardkim/rhwp). If the installed rhwp has no such
# command, replace it with the command of the same function in `rhwp --help`
RHWP_HWPX_COMMAND = "export-hwpx"
RHWP_TIMEOUT_SEC = 300
# Folder where the rhwp setup steps in SKILL.md place the obtained executable. rhwp is found here even when it is not on PATH
RHWP_LOCAL_BIN = Path.home() / ".local" / "bin"

HWPX_SECTION_PATTERN = r"Contents/section\d+\.xml"
# The first-choice result can miss this element (text inside shapes), so its presence decides whether a full text file is added
HWPX_SHAPE_TEXT_TAG = b"drawText"
# Supported range of python-hwpx and python-hwpx-automation (lower bound inclusive, upper bound exclusive).
# Both packages remove public names only at a major boundary, so the upper bound is the next major. The lower bound is the version this script was verified with
HWPX_VERSION_RANGE = ("7.3.1", "8")
HWPX_AUTOMATION_VERSION_RANGE = ("8.3.1", "9")
HWPX_PIP_SPEC = '"python-hwpx>={},<{}" "python-hwpx-automation>={},<{}"'.format(
    *HWPX_VERSION_RANGE, *HWPX_AUTOMATION_VERSION_RANGE)
HWPX_FALLBACK_NOTE = "tables may not come out as Markdown tables"

# Transcription settings
DEFAULT_MODEL = "tiny"
DEFAULT_BEAM_SIZE = 5
# Parameters (millions) and relative speed (vs large) per Whisper model, as published in the OpenAI Whisper repository
# --probe uses them to turn the measured time of the probe model into a time range for every other model
#   lower bound: relative speed ratio. Measured on GPU, so on a CPU it gives the shortest expected time
#   upper bound: parameter ratio. Assumes CPU compute grows with model size, so it gives the longest expected time
MODEL_PARAMS_M = {"tiny": 39, "base": 74, "small": 244, "medium": 769, "large-v3": 1550}
MODEL_RELATIVE_SPEED = {"tiny": 10, "base": 7, "small": 4, "medium": 2, "large-v3": 1}
MODEL_CHOICES = list(MODEL_PARAMS_M)
PROBE_MODEL = "tiny"         # the fastest model to download and run measures machine speed
PROBE_SAMPLE_SEC = 60        # two Whisper windows (30 s each). Shorter samples give noisy measurements
# Automatic language detection checks only the first 30 s by default, so silence at the start leads to a wrong language
# Detection moves on 30 s at a time until a window passes probability 0.5; this is the maximum number of windows (first 5 minutes)
LANGUAGE_DETECTION_SEGMENTS = 10
SAMPLE_RATE = 16000          # Whisper input format (16 kHz mono)
FFMPEG_TIMEOUT_SEC = 600
# The PyAV decoder in faster-whisper 1.2.1 passes av.open the metadata_errors argument that PyAV 19 removed
WHISPER_PIP_SPEC = 'faster-whisper "av<19"'

# Audio and video are transcribed on the device with faster-whisper, so no audio data leaves the device
MEDIA_EXTS = {
    ".ogg", ".opus", ".m4a", ".aac", ".mp3", ".wav", ".flac",
    ".wma", ".webm", ".amr", ".mp4", ".mkv", ".avi", ".mov",
}
CAPTION_EXTS = {".srt", ".vtt"}
LEGACY_EXTS = {".doc", ".ppt"}  # legacy formats with no text extraction engine
# A web address ending in one of these extensions is handled as a file. markitdown decides support for local files
MARKITDOWN_EXTS = {
    ".docx", ".pptx", ".xlsx", ".xls", ".csv", ".json", ".jsonl", ".xml", ".txt", ".md",
    ".epub", ".ipynb", ".msg", ".rss", ".atom", ".jpg", ".jpeg", ".png", ".zip",
}
FILE_EXTS = MARKITDOWN_EXTS | MEDIA_EXTS | CAPTION_EXTS | LEGACY_EXTS | {".pdf", ".hwpx", ".hwp"}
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


# ---------------------------------------------------------------------------
# Common utilities
# ---------------------------------------------------------------------------
class MissingDependency(Exception):
    """A required package is missing. Kept as its own exception so the install command reaches the user unchanged"""


class ZipMediaError(Exception):
    """Where SpeechRecognition is installed, markitdown sends audio inside a ZIP to an external speech recognition service, so conversion stops"""


def require(module_name, pip_spec):
    try:
        return importlib.import_module(module_name)
    except ImportError as exc:
        raise MissingDependency(pip_spec) from exc


def format_duration(seconds):
    h, m, s = int(seconds // 3600), int(seconds % 3600 // 60), int(seconds % 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def parse_time_arg(value):
    """Convert '600', '10:00', '00:10:00', or '00:10:00.5' to seconds"""
    if value is None:
        return None
    seconds = 0.0
    for part in value.replace(",", ".").split(":"):
        seconds = seconds * 60 + float(part)
    return seconds


def now_utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def unique_path(directory, filename):
    """Return a numbered path so an output file of the same name is never overwritten"""
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / filename
    stem, suffix, n = path.stem, path.suffix, 1
    while path.exists():
        path = directory / f"{stem}_{n}{suffix}"
        n += 1
    return path


def truncate(text, max_chars):
    if max_chars > 0 and len(text) > max_chars:
        return text[:max_chars] + TRUNCATION_MARK, True
    return text, False


def postprocess(text):
    # A form feed marks a page boundary, so it becomes a paragraph break before control characters are removed
    text = (text or "").replace("\f", "\n\n")
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    # leading indentation sets list levels and code blocks, so keep it and collapse only spaces between characters
    text = re.sub(r"(?<=\S)[^\S\n]{2,}", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def write_markdown(path, meta, body):
    """Write YAML front matter and body. Values are JSON-quoted so colons in file names and the like do not break the YAML"""
    lines = ["---"] + [f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in meta.items() if v is not None]
    path.write_text("\n".join(lines + ["---"]) + "\n\n" + body, encoding="utf-8")
    print(f"[INFO] saved: {path}", file=sys.stderr)


# ---------------------------------------------------------------------------
# Markdown tables and chunks
# ---------------------------------------------------------------------------
def clean_cell(text):
    if not text:
        return ""
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def rows_to_md(rows):
    """Line breaks and vertical bars inside a cell break the table, so whitespace is collapsed and bars are escaped"""
    rows = [[clean_cell(c).replace("|", "\\|") for c in r] for r in rows if r]
    if not rows:
        return ""
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    lines = ["| " + " | ".join(rows[0]) + " |", "| " + " | ".join(["---"] * width) + " |"]
    lines += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return "\n".join(lines)


def split_by_size(parts, size, joiner="\n\n"):
    chunks, cur = [], ""
    for part in parts:
        if len(cur) + len(part) > size and cur.strip():
            chunks.append(cur.strip())
            cur = part
        else:
            cur = cur + joiner + part if cur else part
    if cur.strip():
        chunks.append(cur.strip())
    return chunks


def chunk_by_heading(text, size):
    """Split by headings (#), group to the target size, and split oversized chunks again by paragraph"""
    sections = [s for s in re.split(r"(?m)^(?=#{1,6}\s)", text) if s.strip()]
    final = []
    for chunk in split_by_size(sections, size):
        if len(chunk) <= size * OVERSIZE_CHUNK_FACTOR:
            final.append(chunk)
        else:
            final.extend(split_by_size(chunk.split("\n\n"), size))
    return final or [text]


# ---------------------------------------------------------------------------
# Engine chain: an empty result also counts as a failure and the next engine runs
# ---------------------------------------------------------------------------
def run_engine_chain(path, engines, fallback_note=""):
    """Try the engines in order. With fallback_note, a result from an engine other than the first prints a [WARN] line"""
    errors, raised = [], False
    for name, engine in engines:
        try:
            text = engine(path)
            if text and text.strip():
                if errors and fallback_note:
                    print(f"[WARN] converted with {name} (first choice {errors[0]}). {fallback_note}", file=sys.stderr)
                return text, name
            errors.append(f"{name}: empty result")
        except Exception as exc:
            errors.append(f"{name}: {exc}")
            raised = True
        print(f"[INFO] {errors[-1]} -> switching to the next engine", file=sys.stderr)
    # if every engine returned an empty result without an error, the source document is treated as empty
    if not raised:
        return "", engines[0][0]
    raise RuntimeError(" / ".join(errors))


# ---------------------------------------------------------------------------
# markitdown (PDF body and other formats)
# ---------------------------------------------------------------------------
def parse_markitdown(path):
    markitdown = require("markitdown", MARKITDOWN_PIP_SPEC)
    return markitdown.MarkItDown(enable_plugins=False).convert(str(path)).text_content or ""


def extract_pdf_tables(path):
    """Convert tables on each page to Markdown with pdfplumber. Returns None when there are no tables"""
    pdfplumber = require("pdfplumber", "pdfplumber")
    blocks = []
    with pdfplumber.open(str(path)) as pdf:
        for page_no, page in enumerate(pdf.pages, 1):
            for table_no, table in enumerate(page.extract_tables(), 1):
                md = rows_to_md(table)
                if md:
                    blocks.append(f"### Page {page_no} Table {table_no}\n\n{md}")
    return "\n\n".join(blocks) if blocks else None


def zip_contains_media(path):
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as zf:
            return any(Path(n).suffix.lower() in MEDIA_EXTS for n in zf.namelist())
    return False


# ---------------------------------------------------------------------------
# HWPX: python-hwpx-automation -> python-hwpx -> section XML
# ---------------------------------------------------------------------------
def version_numbers(version):
    return tuple(int(n) for n in version.split("+")[0].split(".") if n.isdigit())


def hwpx_version_supported(version):
    """True if the python-hwpx version is inside HWPX_VERSION_RANGE. A version string without readable numbers passes unchecked"""
    found = version_numbers(version)
    low, high = (version_numbers(v) for v in HWPX_VERSION_RANGE)
    return len(found) < 2 or low <= found < high


def parse_hwpx_to_markdown(path):
    """First-choice path that writes tables as Markdown tables"""
    try:
        import hwpx
        if not hwpx_version_supported(hwpx.__version__):
            raise ImportError(f"python-hwpx {hwpx.__version__} is outside the supported range")
        from hwpx_automation.markdown import to_markdown
    except ImportError as exc:
        # a failure caused by the installed packages carries the install command and moves on to the next path
        raise RuntimeError(f"{exc}. Install with: python -m pip install {HWPX_PIP_SPEC}") from exc
    return to_markdown(str(path), include_tables=True)


def parse_hwpx_text_extractor(path):
    from hwpx.tools.text_extractor import TextExtractor
    with TextExtractor(str(path)) as extractor:
        return extractor.extract_text(
            paragraph_separator="\n\n", skip_empty=True,
            include_nested=True, object_behavior="skip", preserve_breaks=True,
        )


def parse_hwpx_xml(path):
    """Read the section XML directly when python-hwpx fails. Tables are collected after the body text"""
    bs4 = require("bs4", "beautifulsoup4 lxml")
    texts, tables_md = [], []
    with zipfile.ZipFile(path) as zf:
        sections = sorted(
            (n for n in zf.namelist() if re.fullmatch(HWPX_SECTION_PATTERN, n)),
            key=lambda n: int(re.search(r"\d+", n).group()),
        )
        for name in sections:
            soup = bs4.BeautifulSoup(zf.read(name), "lxml-xml")
            for p in soup.find_all("hp:p"):
                if p.find_parent("hp:tbl"):
                    continue  # paragraphs inside tables are handled by the table conversion below
                # text of nested paragraphs (text boxes and the like) is printed by those paragraphs, so it is left out here
                own = "".join(t.get_text() for t in p.find_all("hp:t")
                              if t.find_parent("hp:p") is p).strip()
                if own:
                    texts.append(own)
            for tbl in soup.find_all("hp:tbl"):
                rows = [[" ".join(t.get_text() for t in cell.find_all("hp:t"))
                         for cell in row.find_all("hp:tc", recursive=False)]
                        for row in tbl.find_all("hp:tr", recursive=False)]
                if rows:
                    tables_md.append(rows_to_md(rows))
    return "\n\n".join(texts + tables_md)


def hwpx_has_shape_text(path):
    try:
        with zipfile.ZipFile(path) as zf:
            return any(HWPX_SHAPE_TEXT_TAG in zf.read(n) for n in zf.namelist()
                       if re.fullmatch(HWPX_SECTION_PATTERN, n))
    except (zipfile.BadZipFile, OSError):
        return False


HWPX_ENGINES = [
    ("python-hwpx-automation/to_markdown", parse_hwpx_to_markdown),
    ("python-hwpx/TextExtractor", parse_hwpx_text_extractor),
    ("BeautifulSoup/XML", parse_hwpx_xml),
]


# ---------------------------------------------------------------------------
# HWP: python-hwpx-automation -> rhwp -> pyhwp
# ---------------------------------------------------------------------------
def parse_hwp_pyhwp(path):
    # run hwp5txt with the current Python so the same environment's pyhwp is used regardless of PATH
    # hwp5txt writes UTF-8 bytes, so decode as UTF-8 regardless of the OS default encoding
    cmd = [sys.executable, "-c", "import sys; from hwp5.hwp5txt import main; sys.exit(main())", str(path)]
    result = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace",
                            timeout=HWP5TXT_TIMEOUT_SEC)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip()[-200:] or f"exit code {result.returncode}")
    return result.stdout


def find_rhwp():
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


def parse_hwp_rhwp(path):
    """Convert HWP to HWPX with rhwp, then run the HWPX engines in order. Tables come out as Markdown tables"""
    rhwp = find_rhwp()
    if not rhwp:
        raise RuntimeError("rhwp executable not found")
    with tempfile.TemporaryDirectory() as tmp:
        hwpx_path = Path(tmp) / (Path(path).stem + ".hwpx")
        result = subprocess.run([rhwp, RHWP_HWPX_COMMAND, str(path), str(hwpx_path)],
                                capture_output=True, text=True, timeout=RHWP_TIMEOUT_SEC)
        if result.returncode != 0 or not hwpx_path.exists():
            raise RuntimeError((result.stderr or result.stdout).strip()[-200:] or f"exit code {result.returncode}")
        return run_engine_chain(hwpx_path, HWPX_ENGINES)[0]


# python-hwpx can also open HWP 5.0 files, so to_markdown, which writes tables as Markdown tables, runs first
HWP_ENGINES = [
    ("python-hwpx-automation/to_markdown", parse_hwpx_to_markdown),
    ("rhwp/export-hwpx", parse_hwp_rhwp),
    ("pyhwp/hwp5txt", parse_hwp_pyhwp),
]


# ---------------------------------------------------------------------------
# Captions: timing lines, style tags and consecutive duplicate lines removed
# ---------------------------------------------------------------------------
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
            continue  # WEBVTT header, NOTE, STYLE, or a block with only a number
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


# ---------------------------------------------------------------------------
# Audio and video: local faster-whisper transcription
# ---------------------------------------------------------------------------
def decode_audio(path):
    """Decode to 16 kHz mono PCM through an ffmpeg pipe when ffmpeg exists. Otherwise use the PyAV decoder bundled with faster-whisper"""
    np = require("numpy", WHISPER_PIP_SPEC)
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
        require("faster_whisper", WHISPER_PIP_SPEC)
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
    print(f"[INFO] decoded: {path.name} {format_duration(full_duration)} ({decoder})", file=sys.stderr)
    target = audio[first:last]
    if len(target) == 0:
        raise RuntimeError("the processing range is empty (check --start and --end)")
    return target, full_duration, decoder


def load_whisper(model_size):
    require("faster_whisper", WHISPER_PIP_SPEC)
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
    began = time.perf_counter()  # model download and load time are left out of the measurement
    _, info = run_whisper(model, sample, language, beam_size)
    realtime_factor = (time.perf_counter() - began) / sample_sec
    return {
        "source": str(path),
        "kind": "media_probe",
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


# ---------------------------------------------------------------------------
# Web addresses
# ---------------------------------------------------------------------------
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
    for ext in sorted(FILE_EXTS, key=len, reverse=True):
        if url_path.endswith(ext):
            return ext
    return None


def filename_from_url(url, ext):
    base = Path(unquote(urlparse(url).path)).name
    if not base:
        return f"document_{hashlib.md5(url.encode()).hexdigest()[:8]}{ext}"
    return base if base.lower().endswith(ext) else base + ext


def extract_web_page(page_html, url):
    """Returns: (body Markdown, engine name, metadata such as title and author)"""
    trafilatura = require("trafilatura", "trafilatura")
    fallback = HtmlTextExtractor()
    try:
        fallback.feed(page_html)
    except Exception:
        pass
    text, engine = None, "trafilatura"
    try:
        text = trafilatura.extract(
            page_html, include_comments=False, include_tables=True, output_format="markdown"
        )
    except Exception as exc:
        print(f"[INFO] trafilatura failed: {exc}", file=sys.stderr)
    if not text or len(text.strip()) <= MIN_WEB_TEXT_CHARS:
        text, engine = fallback.text(), "htmlparser_fallback"
    meta = {"title": fallback.title or None}
    try:
        found = trafilatura.extract_metadata(page_html, default_url=url)
        if found:
            meta.update({"title": found.title or meta["title"], "author": found.author,
                         "date": found.date, "site": found.sitename})
    except Exception:
        pass
    return text, engine, meta


# ---------------------------------------------------------------------------
# Conversion and saving
# ---------------------------------------------------------------------------
def conversion(kind, engine, text, meta=None, warnings=None, extras=None):
    """Conversion result. extras is a list of (summary key, file name suffix, engine name, content producer)"""
    return {"kind": kind, "engine": engine, "text": text, "meta": meta or {},
            "warnings": warnings or [], "extras": extras or []}


def convert_document(path):
    ext = path.suffix.lower()
    if ext == ".zip" and zip_contains_media(path):
        raise ZipMediaError("the ZIP contains audio or video files. Unpack it and convert each file separately")
    if ext == ".pdf":
        return conversion("document", "markitdown", parse_markitdown(path),
                          extras=[("tables_path", "_tables.md", "pdfplumber", lambda: extract_pdf_tables(path))])
    if ext == ".hwpx":
        text, engine = run_engine_chain(path, HWPX_ENGINES, HWPX_FALLBACK_NOTE)
        if engine != HWPX_ENGINES[0][0]:
            return conversion("document", engine, text, warnings=["hwpx_table_fallback"])
        extras = []
        if hwpx_has_shape_text(path):
            extras.append(("fulltext_path", "_fulltext.md", "python-hwpx/TextExtractor",
                           lambda: parse_hwpx_text_extractor(path)))
        return conversion("document", engine, text, extras=extras)
    if ext == ".hwp":
        text, engine = run_engine_chain(path, HWP_ENGINES)
        warnings = []
        if engine == "pyhwp/hwp5txt" and any(p in text for p in HWP5TXT_PLACEHOLDERS):
            print("[WARN] converted with pyhwp/hwp5txt. Tables and figures are replaced by <표> and <그림>", file=sys.stderr)
            warnings.append("hwp_table_placeholder")
        return conversion("document", engine, text, warnings=warnings)
    try:
        return conversion("document", "markitdown", parse_markitdown(path))
    except Exception as exc:
        if type(exc).__name__ == "UnsupportedFormatException":
            return None
        raise


def convert_file(path, args):
    """Returns: the conversion result, or None for a format with no text extraction"""
    ext = path.suffix.lower()
    if ext in LEGACY_EXTS:
        return None
    if ext in CAPTION_EXTS:
        lines, cues = parse_captions(path, args.start, args.end, args.timestamps)
        return conversion("captions", "caption_cleaner", "\n\n".join(lines), {"cue_count": cues})
    if ext in MEDIA_EXTS:
        # a blank line between transcript segments separates them when rendered and lets --chunk split by paragraph
        lines, meta = transcribe(path, args.model, args.language, args.beam_size,
                                 args.start, args.end, args.timestamps)
        return conversion("media", "faster-whisper", "\n\n".join(lines), meta)
    return convert_document(path)


def save_conversion(conv, source, fmt, stem, args):
    """Save the body (or chunks) and the extra files, then return the result summary"""
    text = postprocess(conv["text"])
    warnings = conv["warnings"]
    if len(text) < MIN_TEXT_CHARS:
        warnings.append("text_empty")
    result = {"source": source, "format": fmt, "kind": conv["kind"], "engine": conv["engine"],
              **conv["meta"], "warnings": warnings}
    meta = {"source": source, "format": fmt, "engine": conv["engine"], "parsed_at": now_utc(), **conv["meta"]}
    if args.chunk:
        chunk_dir = args.out_dir / f"{stem}_chunks"
        chunks = chunk_by_heading(text, args.chunk_size)
        paths = []
        for idx, chunk in enumerate(chunks, 1):
            out = unique_path(chunk_dir, f"{stem}_chunk_{idx:03d}.md")
            write_markdown(out, {**meta, "char_count": len(chunk), "chunk": idx, "total_chunks": len(chunks)}, chunk)
            paths.append(str(out))
        result.update({"chunk_paths": paths, "char_count": len(text), "truncated": False})
    else:
        text, truncated = truncate(text, args.max_chars)
        out = unique_path(args.out_dir, f"{stem}_parsed.md")
        write_markdown(out, {**meta, "char_count": len(text)}, text)
        result.update({"output_path": str(out), "char_count": len(text), "truncated": truncated})
    for key, suffix, engine, producer in conv["extras"]:
        try:
            content = postprocess(producer() or "")
        except Exception as exc:
            print(f"[WARN] {stem}{suffix} not created: {exc}", file=sys.stderr)
            continue
        if content:
            out = unique_path(args.out_dir, f"{stem}{suffix}")
            write_markdown(out, {**meta, "engine": engine, "char_count": len(content)}, content)
            result[key] = str(out)
    return result


def process_file(path, args, source=None):
    source = source or str(path)
    fmt = path.suffix.lower().lstrip(".")
    conv = convert_file(path, args)
    if conv is None:
        return {"source": source, "format": fmt, "kind": "unsupported", "warnings": ["unsupported_extract"]}
    return save_conversion(conv, source, fmt, path.stem, args)


def process_url(url, args):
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
            print(f"[INFO] downloaded: {local} ({len(resp.content):,} bytes)", file=sys.stderr)
            return {**process_file(local, args, source=final_url), "download_path": str(local)}
        with tempfile.TemporaryDirectory() as tmp:
            local = Path(tmp) / filename
            local.write_bytes(resp.content)
            return process_file(local, args, source=final_url)

    mime = content_type.lower().split(";")[0].strip()
    if "text/html" not in mime and "application/xhtml" not in mime:
        return {"source": final_url, "kind": "unsupported", "content_type": content_type,
                "warnings": ["unsupported_content_type"]}
    text, engine, meta = extract_web_page(resp.text, final_url)
    stem = f"web_{hashlib.md5(final_url.encode()).hexdigest()[:8]}"
    return save_conversion(conversion("web", engine, text, meta), final_url, "html", stem, args)


# ---------------------------------------------------------------------------
# Downloaded file management
# ---------------------------------------------------------------------------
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


# ---------------------------------------------------------------------------
# Command line
# ---------------------------------------------------------------------------
def build_parser():
    ap = argparse.ArgumentParser(description="Convert one input to Markdown and print a JSON summary of the result")
    ap.add_argument("source", nargs="?", help="file path or http(s) address")
    ap.add_argument("--out-dir", type=Path, default=Path(DEFAULT_OUT_DIR), help="output folder")
    ap.add_argument("--chunk", action="store_true", help="save as chunk files split by headings and paragraphs")
    ap.add_argument("--chunk-size", type=int, default=DEFAULT_CHUNK_SIZE, help="target characters per chunk")
    ap.add_argument("--max-chars", type=int, default=0, help="maximum characters of body text (0 means no limit)")
    ap.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT_SEC, help="web request timeout in seconds")
    ap.add_argument("--download", action="store_true", help="keep the original file of a web address in the downloads folder")
    ap.add_argument("--start", help="start time for captions and audio (e.g. 00:10:00)")
    ap.add_argument("--end", help="end time for captions and audio (e.g. 00:25:00)")
    ap.add_argument("--timestamps", action="store_true", help="prefix caption and transcript segments with a time")
    ap.add_argument("--probe", action="store_true", help="estimate transcription time per model from a sample transcription (audio and video files only)")
    ap.add_argument("--model", default=DEFAULT_MODEL, choices=MODEL_CHOICES, help="Whisper model size")
    ap.add_argument("--language", default=None, help="audio language code (e.g. ko, en). Detected automatically when omitted")
    ap.add_argument("--beam-size", type=int, default=DEFAULT_BEAM_SIZE, help="beam search size")
    ap.add_argument("--bundle", nargs="?", const=DEFAULT_BUNDLE_NAME, help="bundle the files in the downloads folder into one ZIP file")
    ap.add_argument("--clean", action="store_true", help="delete the files in the downloads folder")
    return ap


def run(args, ap):
    if args.clean:
        return clean_downloads(args.out_dir)
    if args.bundle:
        return bundle_downloads(args.out_dir, args.bundle)
    if not args.source:
        ap.error("one of source, --bundle, --clean is required")
    if re.match(r"^https?://", args.source, re.IGNORECASE):
        if args.probe:
            ap.error("--probe is for audio and video file paths only")
        return process_url(args.source, args)
    path = Path(args.source)
    if not path.is_file():
        raise FileNotFoundError(f"file not found: {path}")
    if args.probe:
        if path.suffix.lower() not in MEDIA_EXTS:
            ap.error("--probe is for audio and video file paths only")
        return probe_media(path, args.language, args.beam_size, args.start, args.end)
    return process_file(path, args)


def main():
    ap = build_parser()
    args = ap.parse_args()
    try:
        args.start, args.end = parse_time_arg(args.start), parse_time_arg(args.end)
    except ValueError:
        ap.error("invalid --start or --end format (e.g. 00:10:00)")
    try:
        output = run(args, ap)
    except MissingDependency as exc:
        output = {"error": "missing_dependency", "install": f"python -m pip install {exc}"}
        print(json.dumps(output, ensure_ascii=False, indent=2))
        sys.exit(2)
    except Exception as exc:
        message = str(exc)
        if isinstance(exc, ZipMediaError):
            code = "zip_media"
        elif re.search(r"password|encrypt", message, re.IGNORECASE):
            code = "encrypted"
        else:
            code = "failed"
            traceback.print_exc(file=sys.stderr)
        status = getattr(getattr(exc, "response", None), "status_code", None)
        output = {"error": code, "status_code": status, "detail": message[:500]}
        print(json.dumps(output, ensure_ascii=False, indent=2))
        sys.exit(1)
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
