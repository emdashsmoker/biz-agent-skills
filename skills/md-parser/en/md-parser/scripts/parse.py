#!/usr/bin/env python3
"""md-parser: converts document files to Markdown

Engines
    PDF   markitdown (body) + pdfplumber (ruled tables, separate file only when tables exist)
    HWPX  python-hwpx-automation to_markdown -> python-hwpx TextExtractor -> BeautifulSoup
          if shapes such as text boxes contain text, add the TextExtractor full text as a separate file
    HWP   python-hwpx-automation to_markdown -> rhwp HWPX conversion, then the HWPX engines -> pyhwp hwp5txt -> direct olefile parsing
          if the hwp5txt result contains <표> or <그림> placeholders, add the olefile full text as a separate file
    Audio local faster-whisper transcription (ffmpeg first, PyAV decoding when ffmpeg is missing)
    Other markitdown

Usage
    python parse.py <input file> <output.md>
    python parse.py <input file> <output folder> --chunk [--chunk-size 2000]
    python parse.py <audio or video file> --probe [--language en]
    python parse.py <audio or video file> <output.md> --model small [--language en]

본 제품은 한컴의 HWP 문서 파일(.hwp) 공개 문서를 참고하여 개발하였습니다.
(This product was developed with reference to the HWP document file (.hwp) specification published by Hancom.)
"""

import argparse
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
import zipfile
import zlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Optional

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
DEFAULT_CHUNK_SIZE = 2000
# A heading-based chunk larger than this multiple of the target size is split again by paragraph
OVERSIZE_CHUNK_FACTOR = 1.5
HWP5TXT_TIMEOUT_SEC = 60
# HWP -> HWPX conversion command of rhwp (https://github.com/edwardkim/rhwp). rhwp command names can change, so
# if this name is missing in the current version, find the command with the same function in `rhwp --help` and replace it (checked with v0.9.2)
RHWP_HWPX_COMMAND = "export-hwpx"
RHWP_TIMEOUT_SEC = 300

# Audio and video are transcribed on this machine with faster-whisper, so no audio data leaves the machine
MEDIA_EXTENSIONS = {
    ".ogg", ".opus", ".m4a", ".aac", ".mp3", ".wav", ".flac",
    ".wma", ".webm", ".amr", ".mp4", ".mkv", ".avi", ".mov",
}

# pyhwp hwp5txt replaces tables and shapes with these strings and omits their content
HWP5TXT_PLACEHOLDERS = ("<표>", "<그림>")

HWPX_SECTION_PATTERN = r"Contents/section\d+\.xml"
# The first-choice result can miss this element (text inside shapes), so this element decides whether to add the full text file
HWPX_SHAPE_TEXT_TAG = b"drawText"
# Supported range of python-hwpx and python-hwpx-automation (lower bound inclusive, upper bound exclusive).
# Both packages remove public names only at a major boundary, so the upper bound is the next major. The lower bound is the version this script was verified with
HWPX_VERSION_RANGE = ("7.3.1", "8")
HWPX_AUTOMATION_VERSION_RANGE = ("8.3.1", "9")
HWPX_PIP_SPEC = '"python-hwpx>={},<{}" "python-hwpx-automation>={},<{}"'.format(
    *HWPX_VERSION_RANGE, *HWPX_AUTOMATION_VERSION_RANGE)
HWPX_FALLBACK_NOTE = "tables may not come out as Markdown tables"

# Constants from the published HWP 5.0 specification
HWPTAG_PARA_TEXT = 67                 # HWPTAG_BEGIN(16) + 51
HWP_RECORD_SIZE_EXTENDED = 0xFFF      # when the size field has this value, the next 4 bytes hold the real size
HWP_FLAG_COMPRESSED = 0x1
HWP_FLAG_PASSWORD = 0x2
HWP_FLAG_DISTRIBUTION = 0x4
HWP_CONTROL_WCHARS = 8                # WCHARs taken by inline and extended control characters
HWP_SINGLE_WCHAR_CONTROLS = {0, 10, 13, 24, 25, 26, 27, 28, 29, 30, 31}
HWP_CONTROL_TO_TEXT = {9: "\t", 10: "\n", 24: "-", 30: " ", 31: " "}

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
PROBE_MODEL = "tiny"         # fastest model to download and run, used to measure machine speed
PROBE_SAMPLE_SEC = 60        # two Whisper windows (30 s each); shorter samples measure less steadily
# Automatic language detection checks only the first 30 s by default, so silence at the start leads to a wrong language
# Detection moves on 30 s at a time until a window passes probability 0.5; this is the maximum number of windows (first 5 minutes)
LANGUAGE_DETECTION_SEGMENTS = 10
SAMPLE_RATE = 16000          # Whisper input format (16 kHz mono)
FFMPEG_TIMEOUT_SEC = 600
# The PyAV decoder in faster-whisper 1.2.1 passes av.open the metadata_errors argument that PyAV 19 removed
WHISPER_PIP_SPEC = 'faster-whisper "av<19"'


# ---------------------------------------------------------------------------
# Format detection
# ---------------------------------------------------------------------------
def detect_format(filepath: str) -> str:
    ext = Path(filepath).suffix.lower()
    if ext in (".pdf", ".hwp", ".hwpx"):
        return ext.lstrip(".")
    if ext in MEDIA_EXTENSIONS:
        return "media"
    # markitdown decides whether other formats are supported and raises an error if not
    return "markitdown"


def zip_contains_media(filepath: str) -> bool:
    # markitdown sends audio inside a zip to Google when SpeechRecognition is installed, so such audio is converted file by file
    path = Path(filepath)
    if path.suffix.lower() == ".zip" and zipfile.is_zipfile(filepath):
        with zipfile.ZipFile(filepath) as zf:
            return any(Path(n).suffix.lower() in MEDIA_EXTENSIONS for n in zf.namelist())
    return False


# ---------------------------------------------------------------------------
# Engine chain: an empty result also counts as a failure and moves on to the next engine
# ---------------------------------------------------------------------------
def run_engine_chain(filepath: str, engines: list, fallback_note: str = "") -> tuple:
    """Try the engines in order. With fallback_note, print a [WARN] line when an engine other than the first choice produced the result"""
    errors, raised = [], False
    for name, engine in engines:
        try:
            text = engine(filepath)
            if text and text.strip():
                if errors and fallback_note:
                    print(f"[WARN] converted with {name} (first choice {errors[0]}). {fallback_note}", file=sys.stderr)
                return text, name
            errors.append(f"{name}: empty result")
        except Exception as e:
            errors.append(f"{name}: {e}")
            raised = True
        print(f"[INFO] {errors[-1]} -> switching to next engine", file=sys.stderr)
    # if every engine returned an empty result without errors, treat the source as an empty document
    if not raised:
        return "", engines[0][0]
    raise RuntimeError(" / ".join(errors))


# ---------------------------------------------------------------------------
# markitdown (PDF body and other formats)
# ---------------------------------------------------------------------------
def parse_with_markitdown(filepath: str) -> str:
    from markitdown import MarkItDown
    result = MarkItDown(enable_plugins=False).convert(filepath)
    return result.text_content or ""


# ---------------------------------------------------------------------------
# PDF tables: pdfplumber
# ---------------------------------------------------------------------------
def extract_pdf_tables(filepath: str) -> Optional[str]:
    """Return None when there are no tables"""
    import pdfplumber
    blocks = []
    with pdfplumber.open(filepath) as pdf:
        for page_num, page in enumerate(pdf.pages, 1):
            for tbl_num, table in enumerate(page.extract_tables(), 1):
                md = table_to_md(table)
                if md:
                    blocks.append(f"### Page {page_num} Table {tbl_num}\n\n{md}")
    return "\n\n".join(blocks) if blocks else None


# ---------------------------------------------------------------------------
# HWPX: python-hwpx-automation -> python-hwpx -> BeautifulSoup
# ---------------------------------------------------------------------------
def version_numbers(version: str) -> tuple:
    return tuple(int(n) for n in version.split("+")[0].split(".") if n.isdigit())


def hwpx_version_supported(version: str) -> bool:
    """True if the python-hwpx version is inside HWPX_VERSION_RANGE. A version string without readable numbers passes unchecked"""
    found = version_numbers(version)
    low, high = (version_numbers(v) for v in HWPX_VERSION_RANGE)
    return len(found) < 2 or low <= found < high


def parse_hwpx_to_markdown(filepath: str) -> str:
    """First-choice path that writes tables as Markdown tables"""
    try:
        import hwpx
        if not hwpx_version_supported(hwpx.__version__):
            raise ImportError(f"python-hwpx {hwpx.__version__} is outside the supported range")
        from hwpx_automation.markdown import to_markdown
    except ImportError as e:
        # a failure caused by the installed packages carries the install command and moves on to the next path
        raise RuntimeError(f"{e}. Install with: pip install {HWPX_PIP_SPEC}") from e
    return to_markdown(filepath, include_tables=True)


def parse_hwpx_text_extractor(filepath: str) -> str:
    from hwpx.tools.text_extractor import TextExtractor
    with TextExtractor(filepath) as ext:
        return ext.extract_text(
            paragraph_separator="\n\n", skip_empty=True,
            include_nested=True, object_behavior="skip", preserve_breaks=True,
        )


def parse_hwpx_xml(filepath: str) -> str:
    """Read section XML directly when python-hwpx fails. Tables are collected after the body text"""
    from bs4 import BeautifulSoup
    texts, tables_md = [], []
    with zipfile.ZipFile(filepath) as zf:
        sections = sorted(
            (n for n in zf.namelist() if re.fullmatch(HWPX_SECTION_PATTERN, n)),
            key=lambda n: int(re.search(r"\d+", n).group()),
        )
        for name in sections:
            soup = BeautifulSoup(zf.read(name), "lxml-xml")
            for p in soup.find_all("hp:p"):
                if p.find_parent("hp:tbl"):
                    continue  # paragraphs inside tables are handled by the table conversion below
                # text of nested paragraphs (text boxes etc.) is output with that paragraph, so skip it here
                own = "".join(t.get_text() for t in p.find_all("hp:t")
                              if t.find_parent("hp:p") is p).strip()
                if own:
                    texts.append(own)
            for tbl in soup.find_all("hp:tbl"):
                rows = [[" ".join(t.get_text() for t in cell.find_all("hp:t")).strip()
                         for cell in row.find_all("hp:tc", recursive=False)]
                        for row in tbl.find_all("hp:tr", recursive=False)]
                if rows:
                    tables_md.append(rows_to_md(rows))
    return "\n\n".join(texts + tables_md)


def hwpx_has_shape_text(filepath: str) -> bool:
    try:
        with zipfile.ZipFile(filepath) as zf:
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
# HWP: pyhwp -> direct olefile parsing
# ---------------------------------------------------------------------------
def parse_hwp_pyhwp(filepath: str) -> str:
    # run hwp5txt with the current Python so the same environment's pyhwp is used regardless of PATH
    # hwp5txt writes UTF-8 bytes, so decode as UTF-8 regardless of the OS default encoding
    cmd = [sys.executable, "-c",
           "import sys; from hwp5.hwp5txt import main; sys.exit(main())", filepath]
    result = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace",
                            timeout=HWP5TXT_TIMEOUT_SEC)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"exit code {result.returncode}")
    return result.stdout


def parse_hwp_olefile(filepath: str) -> str:
    """Read paragraph text records in BodyText sections following the published HWP 5.0 structure"""
    import olefile
    with olefile.OleFileIO(filepath) as ole:
        if not ole.exists("FileHeader"):
            raise ValueError("not an HWP 5.0 document")
        flags = struct.unpack_from("<I", ole.openstream("FileHeader").read(), 36)[0]
        if flags & HWP_FLAG_PASSWORD:
            raise ValueError("password-protected document")
        if flags & HWP_FLAG_DISTRIBUTION:
            raise ValueError("distribution document with an encrypted body")
        sections = sorted(
            (entry[1] for entry in ole.listdir() if entry[0] == "BodyText"),
            key=lambda s: int(s.replace("Section", "")),
        )
        paragraphs = []
        for section in sections:
            data = ole.openstream(f"BodyText/{section}").read()
            if flags & HWP_FLAG_COMPRESSED:
                data = zlib.decompress(data, -15)
            paragraphs.extend(read_para_texts(data))
    return "\n\n".join(paragraphs)


def read_para_texts(data: bytes) -> list:
    """A record header holds a 10-bit tag, a 10-bit level, and a 12-bit size"""
    paragraphs, pos = [], 0
    while pos + 4 <= len(data):
        header = struct.unpack_from("<I", data, pos)[0]
        pos += 4
        tag, size = header & 0x3FF, (header >> 20) & 0xFFF
        if size == HWP_RECORD_SIZE_EXTENDED:
            size = struct.unpack_from("<I", data, pos)[0]
            pos += 4
        if tag == HWPTAG_PARA_TEXT:
            text = decode_para_text(data[pos:pos + size]).strip()
            if text:
                paragraphs.append(text)
        pos += size
    return paragraphs


def decode_para_text(raw: bytes) -> str:
    """Control characters (0-31) take 1 or 8 WCHARs depending on their type, so skip that many"""
    codes = struct.unpack(f"<{len(raw) // 2}H", raw[:len(raw) // 2 * 2])
    out, i = [], 0
    while i < len(codes):
        code = codes[i]
        if code >= 32:
            out.append(chr(code))
            i += 1
            continue
        out.append(HWP_CONTROL_TO_TEXT.get(code, ""))
        i += 1 if code in HWP_SINGLE_WCHAR_CONTROLS else HWP_CONTROL_WCHARS
    return "".join(out)


def find_rhwp() -> Optional[str]:
    """rhwp on PATH, otherwise rhwp in the folder where cargo install places executables"""
    found = shutil.which("rhwp")
    if found:
        return found
    roots = (os.environ.get("CARGO_INSTALL_ROOT"), os.environ.get("CARGO_HOME"), os.path.expanduser("~/.cargo"))
    for cand in (Path(root) / "bin" / name for root in roots if root for name in ("rhwp", "rhwp.exe")):
        if cand.is_file() and os.access(cand, os.X_OK):
            return str(cand)
    return None


def parse_hwp_rhwp(filepath: str) -> str:
    """Convert HWP to HWPX with rhwp, then run the HWPX engines in order. Tables come out as Markdown tables"""
    rhwp = find_rhwp()
    if not rhwp:
        raise RuntimeError("rhwp executable not found")
    with tempfile.TemporaryDirectory() as tmp:
        hwpx_path = Path(tmp) / (Path(filepath).stem + ".hwpx")
        result = subprocess.run([rhwp, RHWP_HWPX_COMMAND, filepath, str(hwpx_path)],
                                capture_output=True, text=True, timeout=RHWP_TIMEOUT_SEC)
        if result.returncode != 0 or not hwpx_path.exists():
            raise RuntimeError((result.stderr or result.stdout).strip()[-200:] or f"exit code {result.returncode}")
        return run_engine_chain(str(hwpx_path), HWPX_ENGINES)[0]


# python-hwpx can also open HWP 5.0 files, so try to_markdown first because it writes tables as Markdown tables
HWP_ENGINES = [
    ("python-hwpx-automation/to_markdown", parse_hwpx_to_markdown),
    ("rhwp/export-hwpx", parse_hwp_rhwp),
    ("pyhwp/hwp5txt", parse_hwp_pyhwp),
    ("olefile", parse_hwp_olefile),
]


# ---------------------------------------------------------------------------
# Audio and video: local faster-whisper transcription
# ---------------------------------------------------------------------------
class MissingDependency(Exception):
    """A transcription package is missing. Kept as its own exception so the install command reaches the user unchanged"""


def require(module_name: str, pip_spec: str):
    try:
        return importlib.import_module(module_name)
    except ImportError as exc:
        raise MissingDependency(pip_spec) from exc


def format_duration(seconds: float) -> str:
    h, m, s = int(seconds // 3600), int(seconds % 3600 // 60), int(seconds % 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def parse_time_arg(value: Optional[str]) -> Optional[float]:
    """Convert '600', '10:00', '00:10:00', or '00:10:00.5' to seconds"""
    if value is None:
        return None
    parts = [float(p) for p in value.replace(",", ".").split(":")]
    seconds = 0.0
    for part in parts:
        seconds = seconds * 60 + part
    return seconds


def decode_audio(path: Path) -> tuple:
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


def load_target_audio(path: Path, start: Optional[float], end: Optional[float]) -> tuple:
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


def load_whisper(model_size: str):
    require("faster_whisper", WHISPER_PIP_SPEC)
    from faster_whisper import WhisperModel
    return WhisperModel(model_size, device="cpu", compute_type="int8")


def run_whisper(model, audio, language: Optional[str], beam_size: int) -> tuple:
    """faster-whisper yields segments lazily, so the transcription only finishes once they are listed"""
    options = {"beam_size": beam_size}
    if language:
        options["language"] = language
    else:
        options["language_detection_segments"] = LANGUAGE_DETECTION_SEGMENTS
    segments, info = model.transcribe(audio, **options)
    return list(segments), info


def transcribe(path: Path, model_size: str, language: Optional[str], beam_size: int,
               start: Optional[float], end: Optional[float], timestamps: bool) -> tuple:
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


def transcribe_to_markdown(filepath: str, args: argparse.Namespace) -> tuple:
    """Separate segments with blank lines so each is a Markdown paragraph. Paragraphs keep segments apart when rendered and let --chunk split by paragraph"""
    lines, meta = transcribe(Path(filepath), args.model, args.language, args.beam_size,
                             args.start, args.end, args.timestamps)
    return "\n\n".join(lines), "faster-whisper", meta


def middle_sample(audio):
    """Cut the probe sample from the middle of the range to avoid silence and small talk at the edges"""
    size = min(len(audio), PROBE_SAMPLE_SEC * SAMPLE_RATE)
    first = (len(audio) - size) // 2
    return audio[first:first + size]


def estimate_ranges(probe_model_sec: float) -> dict:
    """Scale the probe model's expected time by model size ratios and return a time range per model"""
    speed, params = MODEL_RELATIVE_SPEED[PROBE_MODEL], MODEL_PARAMS_M[PROBE_MODEL]
    return {
        model: {
            "min": format_duration(probe_model_sec * speed / MODEL_RELATIVE_SPEED[model]),
            "max": format_duration(probe_model_sec * MODEL_PARAMS_M[model] / params),
        }
        for model in MODEL_CHOICES
    }


def describe_machine() -> dict:
    """CPU cores and total memory for the model choice guide. Memory is null on Windows, which lacks sysconf"""
    try:
        memory_gb = round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1024 ** 3, 1)
    except (AttributeError, ValueError, OSError):
        memory_gb = None
    return {"cpu_count": os.cpu_count(), "memory_gb": memory_gb}


def probe_media(path: Path, language: Optional[str], beam_size: int,
                start: Optional[float], end: Optional[float]) -> dict:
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


# ---------------------------------------------------------------------------
# Markdown table conversion
# ---------------------------------------------------------------------------
def clean_cell(text: Optional[str]) -> str:
    if not text:
        return ""
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def table_to_md(table: list) -> str:
    if not table or not table[0]:
        return ""
    return rows_to_md([[clean_cell(c) for c in row] for row in table])


def rows_to_md(rows: list) -> str:
    if not rows:
        return ""
    width = max(len(r) for r in rows)
    rows = [[c.replace("|", "\\|") for c in r] + [""] * (width - len(r)) for r in rows]
    lines = ["| " + " | ".join(rows[0]) + " |", "| " + " | ".join(["---"] * width) + " |"]
    lines += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Post-processing, metadata, chunks
# ---------------------------------------------------------------------------
def postprocess(text: str) -> str:
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    # keep leading indentation because it defines list nesting and code blocks; collapse only spaces between characters
    text = re.sub(r"(?<=\S)[^\S\n]{2,}", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def build_metadata(source: str, fmt: str, engine: str, char_count: int,
                   chunk_idx: Optional[int] = None, total: Optional[int] = None,
                   extra: Optional[dict] = None) -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    # write as a JSON string so YAML stays valid even if the file name contains a colon
    lines = ["---", f"source: {json.dumps(source, ensure_ascii=False)}", f"format: {fmt}",
             f"parsed_at: {now}", f"engine: {engine}", f"char_count: {char_count}"]
    # transcription details (duration, detected language, model and so on), written as JSON strings because times contain colons
    for key, value in (extra or {}).items():
        lines.append(f"{key}: {json.dumps(value, ensure_ascii=False)}")
    if chunk_idx is not None:
        lines.append(f"chunk: {chunk_idx}")
    if total is not None:
        lines.append(f"total_chunks: {total}")
    lines.append("---")
    return "\n".join(lines)


def split_by_size(parts: list, size: int, joiner: str = "\n\n") -> list:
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


def chunk_by_heading(text: str, size: int = DEFAULT_CHUNK_SIZE) -> list:
    """Split at headings (#), group by size, and split oversized chunks again by paragraph"""
    sections = [s for s in re.split(r"(?m)^(?=#{1,6}\s)", text) if s.strip()]
    final = []
    for chunk in split_by_size(sections, size):
        if len(chunk) <= size * OVERSIZE_CHUNK_FACTOR:
            final.append(chunk)
        else:
            final.extend(split_by_size(chunk.split("\n\n"), size))
    return final or [text]


# ---------------------------------------------------------------------------
# File writing
# ---------------------------------------------------------------------------
def write_md(path: Path, metadata: str, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(metadata + "\n\n" + body, encoding="utf-8")
    print(f"[INFO] saved: {path}")


def write_extra_file(out_dir: Path, name: str, src: str, ext: str,
                     engine: str, producer: Callable[[], Optional[str]]) -> None:
    """Write a supplementary file (PDF tables, HWP or HWPX full text) next to the body file only when it has content"""
    try:
        content = producer()
    except Exception as e:
        print(f"[WARN] failed to create {name}: {e}", file=sys.stderr)
        return
    if not content or not content.strip():
        print(f"[INFO] {name} has no content (file not created)")
        return
    content = postprocess(content)
    write_md(out_dir / name, build_metadata(src, ext, engine, len(content)), content)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def parse(filepath: str, fmt: str) -> tuple:
    if fmt == "pdf":
        return parse_with_markitdown(filepath), "markitdown"
    if fmt == "hwpx":
        return run_engine_chain(filepath, HWPX_ENGINES, HWPX_FALLBACK_NOTE)
    if fmt == "hwp":
        return run_engine_chain(filepath, HWP_ENGINES)
    return parse_with_markitdown(filepath), "markitdown"


def exit_with_error(error: Exception) -> None:
    """Print the install command for a missing package or the cause of any other error, then exit"""
    if isinstance(error, MissingDependency):
        print(f"[ERROR] transcription package missing. Install command: python -m pip install {error}", file=sys.stderr)
    else:
        print(f"[ERROR] parsing failed: {error}", file=sys.stderr)
    sys.exit(1)


def main() -> None:
    ap = argparse.ArgumentParser(description="Convert document files to Markdown")
    ap.add_argument("input", help="input file path")
    ap.add_argument("output", nargs="?",
                    help="output .md file path (output folder with --chunk, omitted with --probe)")
    ap.add_argument("--chunk", action="store_true", help="split by headings and paragraphs")
    ap.add_argument("--chunk-size", type=int, default=DEFAULT_CHUNK_SIZE, help="target characters per chunk")
    ap.add_argument("--probe", action="store_true",
                    help="estimate transcription time per model from a sample transcription (audio and video only)")
    ap.add_argument("--model", default=DEFAULT_MODEL, choices=MODEL_CHOICES, help="Whisper model size")
    ap.add_argument("--language", default=None, help="audio language code (e.g. ko, en). Detected automatically when omitted")
    ap.add_argument("--beam-size", type=int, default=DEFAULT_BEAM_SIZE, help="beam search size")
    ap.add_argument("--start", help="start time for audio (e.g. 00:10:00)")
    ap.add_argument("--end", help="end time for audio (e.g. 00:25:00)")
    ap.add_argument("--timestamps", action="store_true", help="prefix each transcript segment with a time")
    args = ap.parse_args()
    try:
        args.start, args.end = parse_time_arg(args.start), parse_time_arg(args.end)
    except ValueError:
        ap.error("invalid --start or --end format (e.g. 00:10:00)")

    src_path = Path(args.input)
    if not src_path.is_file():
        print(f"[ERROR] file not found: {args.input}", file=sys.stderr)
        sys.exit(1)
    if zip_contains_media(args.input):
        print("[ERROR] the ZIP file contains audio or video. Extract it and convert each file separately", file=sys.stderr)
        sys.exit(2)

    fmt = detect_format(args.input)
    if args.probe:
        if fmt != "media":
            ap.error("--probe works only with audio and video files")
        try:
            result = probe_media(src_path, args.language, args.beam_size, args.start, args.end)
        except Exception as e:
            exit_with_error(e)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    if not args.output:
        ap.error("output path required (may be omitted only with --probe)")

    src, stem = src_path.name, src_path.stem
    ext = src_path.suffix.lower().lstrip(".")
    print(f"[INFO] input: {src} | format: {fmt}")

    media_meta = None
    try:
        if fmt == "media":
            text, engine, media_meta = transcribe_to_markdown(args.input, args)
        else:
            text, engine = parse(args.input, fmt)
    except Exception as e:
        exit_with_error(e)

    text = postprocess(text)
    print(f"[INFO] engine: {engine} | characters: {len(text):,}")
    if not text:
        print("[WARN] no text extracted", file=sys.stderr)

    if args.chunk:
        out_dir = Path(args.output)
        chunks = chunk_by_heading(text, args.chunk_size)
        print(f"[INFO] chunks: {len(chunks)}")
        for i, chunk in enumerate(chunks, 1):
            meta = build_metadata(src, ext, engine, len(chunk), i, len(chunks), media_meta)
            write_md(out_dir / f"{stem}_chunk_{i:03d}.md", meta, chunk)
    else:
        out_dir = Path(args.output).parent
        meta = build_metadata(src, ext, engine, len(text), extra=media_meta)
        write_md(Path(args.output), meta, text)

    path = args.input
    extras = []
    if fmt == "pdf":
        extras.append(("_tables.md", "pdfplumber", lambda: extract_pdf_tables(path)))
    if engine == "pyhwp/hwp5txt" and any(p in text for p in HWP5TXT_PLACEHOLDERS):
        extras.append(("_fulltext.md", "olefile", lambda: parse_hwp_olefile(path)))
    if engine == "python-hwpx-automation/to_markdown" and hwpx_has_shape_text(path):
        extras.append(("_fulltext.md", "python-hwpx/TextExtractor",
                       lambda: parse_hwpx_text_extractor(path)))
    for suffix, extra_engine, producer in extras:
        write_extra_file(out_dir, stem + suffix, src, ext, extra_engine, producer)

    print("[INFO] done")


if __name__ == "__main__":
    main()
