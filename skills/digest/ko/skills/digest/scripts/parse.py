#!/usr/bin/env python3
"""입력 자료 1건을 마크다운 파일로 변환하고 결과 요약을 JSON으로 출력하는 스크립트

입력 종류별 처리 순서
    웹 주소(http, https)  httpx로 수신. 웹 페이지는 trafilatura로 본문을 추출하고 실패하면 단순 HTML 추출
                          파일 주소는 내려받은 뒤 같은 확장자의 파일과 같은 순서로 처리
    PDF                   markitdown(본문) + pdfplumber(선이 그어진 표, 표가 있을 때만 별도 파일)
    HWPX                  python-hwpx-automation to_markdown -> python-hwpx TextExtractor -> 섹션 XML 직접 읽기
                          글상자 같은 도형 안 글자가 있으면 TextExtractor 전체 텍스트를 별도 파일로 추가
    HWP                   python-hwpx-automation to_markdown -> rhwp로 HWPX 변환 후 HWPX 순서 -> pyhwp hwp5txt
    자막(.srt, .vtt)      시간 정보, 서식 태그, 연속 중복 줄 삭제
    음성, 영상            faster-whisper 로컬 전사 (ffmpeg 우선, 미설치 시 PyAV 디코딩)
    그 밖의 파일          markitdown (지원 여부도 markitdown이 판단)

사용 예
    python parse.py report.pdf --out-dir parsed
    python parse.py report.pdf --chunk --chunk-size 2000
    python parse.py "https://example.com/news/123"
    python parse.py "https://example.com/files/plan.hwpx" --download
    python parse.py meeting.m4a --probe
    python parse.py meeting.m4a --model small --language ko
    python parse.py lecture.vtt --start 00:10:00 --end 00:25:00
    python parse.py --bundle
    python parse.py --clean

본 제품은 한컴의 HWP 문서 파일(.hwp) 공개 문서를 참고하여 개발하였습니다.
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
# 설정값
# ---------------------------------------------------------------------------
DEFAULT_OUT_DIR = "parsed"
DOWNLOAD_SUBDIR = "downloads"
DEFAULT_BUNDLE_NAME = "downloads.zip"
DEFAULT_TIMEOUT_SEC = 15
ACCEPT_LANGUAGE = "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7"
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
DEFAULT_CHUNK_SIZE = 2000
# 제목 단위로 묶은 청크가 기준 크기의 이 배수를 넘으면 문단 단위로 다시 나눔
OVERSIZE_CHUNK_FACTOR = 1.5
# trafilatura 결과가 이 글자 수 이하이면 본문 추출 실패로 보고 단순 HTML 추출 결과를 사용
MIN_WEB_TEXT_CHARS = 50
# 결과 본문이 이 글자 수보다 짧으면 스캔 문서, 무음 구간 등으로 보고 text_empty 경고
MIN_TEXT_CHARS = 10
TRUNCATION_MARK = "\n\n[... 이하 생략 ...]"
MARKITDOWN_PIP_SPEC = '"markitdown[pdf,docx,pptx,xlsx,xls,outlook]"'

HWP5TXT_TIMEOUT_SEC = 60
# pyhwp hwp5txt는 표와 도형을 이 문자열로 바꾸고 내용을 출력하지 않음
HWP5TXT_PLACEHOLDERS = ("<표>", "<그림>")
# rhwp(https://github.com/edwardkim/rhwp)의 HWP -> HWPX 변환 명령. 설치된 rhwp에 이 명령이 없으면
# `rhwp --help`에서 같은 기능의 명령으로 교체
RHWP_HWPX_COMMAND = "export-hwpx"
RHWP_TIMEOUT_SEC = 300
# SKILL.md의 rhwp 확보 절차가 확보한 실행 파일을 두는 폴더. PATH에 없어도 이 폴더에서 찾음
RHWP_LOCAL_BIN = Path.home() / ".local" / "bin"

HWPX_SECTION_PATTERN = r"Contents/section\d+\.xml"
# 1순위 변환 결과에 이 요소(도형 안 글자)가 빠질 수 있어 전체 텍스트 파일의 추가 여부를 이 요소로 확인
HWPX_SHAPE_TEXT_TAG = b"drawText"
# python-hwpx와 python-hwpx-automation의 지원 범위 (하한 이상, 상한 미만).
# 두 패키지는 공개 이름을 major 경계에서만 삭제하므로 상한은 다음 major. 하한은 이 스크립트의 동작을 확인한 버전
HWPX_VERSION_RANGE = ("7.3.1", "8")
HWPX_AUTOMATION_VERSION_RANGE = ("8.3.1", "9")
HWPX_PIP_SPEC = '"python-hwpx>={},<{}" "python-hwpx-automation>={},<{}"'.format(
    *HWPX_VERSION_RANGE, *HWPX_AUTOMATION_VERSION_RANGE)
HWPX_FALLBACK_NOTE = "표가 마크다운 표로 나오지 않을 수 있음"

# 음성 전사 설정
DEFAULT_MODEL = "tiny"
DEFAULT_BEAM_SIZE = 5
# Whisper 모델별 매개변수 수(백만)와 상대 속도(large 기준). OpenAI Whisper 저장소 공개 값
# --probe가 시범 모델의 실측 시간을 다른 모델의 예상 시간 범위로 환산할 때 사용
#   하한: 상대 속도 비율. GPU 측정값이므로 CPU 기준으로는 최소 예상 시간
#   상한: 매개변수 수 비율. CPU 연산량이 모델 크기에 비례한다고 가정한 최대 예상 시간
MODEL_PARAMS_M = {"tiny": 39, "base": 74, "small": 244, "medium": 769, "large-v3": 1550}
MODEL_RELATIVE_SPEED = {"tiny": 10, "base": 7, "small": 4, "medium": 2, "large-v3": 1}
MODEL_CHOICES = list(MODEL_PARAMS_M)
PROBE_MODEL = "tiny"         # 내려받기와 실행이 가장 빠른 모델로 기기 속도 측정
PROBE_SAMPLE_SEC = 60        # Whisper 처리 단위(30초) 2개 분량. 짧으면 측정 편차가 커짐
# 언어 자동 감지는 기본값으로 앞 30초만 확인하므로 녹음 앞부분이 무음이면 다른 언어로 감지됨
# 감지 확률이 0.5를 넘는 구간이 나올 때까지 30초 단위로 이어서 확인하며 이 값은 확인할 최대 구간 수(앞 5분)
LANGUAGE_DETECTION_SEGMENTS = 10
SAMPLE_RATE = 16000          # Whisper 입력 규격(16kHz 모노)
FFMPEG_TIMEOUT_SEC = 600
# faster-whisper 1.2.1의 PyAV 디코더는 PyAV 19에서 제거된 av.open의 metadata_errors 인자를 사용
WHISPER_PIP_SPEC = 'faster-whisper "av<19"'

# 음성과 영상은 faster-whisper로 기기 안에서 전사하므로 음성 데이터가 외부로 전송되지 않음
MEDIA_EXTS = {
    ".ogg", ".opus", ".m4a", ".aac", ".mp3", ".wav", ".flac",
    ".wma", ".webm", ".amr", ".mp4", ".mkv", ".avi", ".mov",
}
CAPTION_EXTS = {".srt", ".vtt"}
LEGACY_EXTS = {".doc", ".ppt"}  # 텍스트 추출 엔진이 없는 구형 형식
# 웹 주소의 끝이 이 확장자이면 웹 페이지 대신 파일로 처리. 로컬 파일의 지원 여부는 markitdown이 판단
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
# 공통 유틸리티
# ---------------------------------------------------------------------------
class MissingDependency(Exception):
    """패키지 미설치. 설치 명령을 그대로 안내하기 위해 별도 예외로 분리"""


class ZipMediaError(Exception):
    """markitdown은 SpeechRecognition이 설치된 환경에서 ZIP 안의 음성을 외부 음성 인식 서비스로 전송하므로 변환을 중단"""


def require(module_name, pip_spec):
    try:
        return importlib.import_module(module_name)
    except ImportError as exc:
        raise MissingDependency(pip_spec) from exc


def format_duration(seconds):
    h, m, s = int(seconds // 3600), int(seconds % 3600 // 60), int(seconds % 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def parse_time_arg(value):
    """'600', '10:00', '00:10:00', '00:10:00.5' 형식을 초 단위로 변환"""
    if value is None:
        return None
    seconds = 0.0
    for part in value.replace(",", ".").split(":"):
        seconds = seconds * 60 + float(part)
    return seconds


def now_utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def unique_path(directory, filename):
    """같은 이름의 결과 파일을 덮어쓰지 않도록 번호를 붙인 경로를 반환"""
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
    # 쪽 나눔 문자는 쪽 경계이므로 삭제 전에 문단 경계로 바꿔 앞뒤 쪽 글자의 결합을 방지
    text = (text or "").replace("\f", "\n\n")
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    # 줄 앞 들여쓰기는 목록 계층과 코드 블록을 결정하므로 유지하고 글자 사이 공백만 줄임
    text = re.sub(r"(?<=\S)[^\S\n]{2,}", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def write_markdown(path, meta, body):
    """YAML 머리말과 본문을 저장. 파일명의 콜론 등이 YAML을 깨지 않도록 값은 JSON 문자열로 기록"""
    lines = ["---"] + [f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in meta.items() if v is not None]
    path.write_text("\n".join(lines + ["---"]) + "\n\n" + body, encoding="utf-8")
    print(f"[INFO] 저장: {path}", file=sys.stderr)


# ---------------------------------------------------------------------------
# 마크다운 표와 청크
# ---------------------------------------------------------------------------
def clean_cell(text):
    if not text:
        return ""
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def rows_to_md(rows):
    """칸 안의 줄바꿈과 세로선은 표 구조를 깨므로 공백 정리와 이스케이프 후 표로 작성"""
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
    """제목(#) 단위로 나눈 뒤 크기 기준으로 묶고, 지나치게 큰 청크는 문단 단위로 다시 나눔"""
    sections = [s for s in re.split(r"(?m)^(?=#{1,6}\s)", text) if s.strip()]
    final = []
    for chunk in split_by_size(sections, size):
        if len(chunk) <= size * OVERSIZE_CHUNK_FACTOR:
            final.append(chunk)
        else:
            final.extend(split_by_size(chunk.split("\n\n"), size))
    return final or [text]


# ---------------------------------------------------------------------------
# 엔진 연쇄 실행: 빈 결과도 실패로 보고 다음 엔진으로 넘어감
# ---------------------------------------------------------------------------
def run_engine_chain(path, engines, fallback_note=""):
    """엔진을 순서대로 시도. fallback_note가 있으면 1순위가 아닌 엔진의 결과에 [WARN] 줄을 출력"""
    errors, raised = [], False
    for name, engine in engines:
        try:
            text = engine(path)
            if text and text.strip():
                if errors and fallback_note:
                    print(f"[WARN] {name} 경로로 변환 (1순위 {errors[0]}). {fallback_note}", file=sys.stderr)
                return text, name
            errors.append(f"{name}: 빈 결과")
        except Exception as exc:
            errors.append(f"{name}: {exc}")
            raised = True
        print(f"[INFO] {errors[-1]} -> 다음 엔진으로 전환", file=sys.stderr)
    # 모든 엔진이 오류 없이 빈 결과를 냈다면 원본이 비어 있는 문서로 봄
    if not raised:
        return "", engines[0][0]
    raise RuntimeError(" / ".join(errors))


# ---------------------------------------------------------------------------
# markitdown (PDF 본문 및 기타 포맷)
# ---------------------------------------------------------------------------
def parse_markitdown(path):
    markitdown = require("markitdown", MARKITDOWN_PIP_SPEC)
    return markitdown.MarkItDown(enable_plugins=False).convert(str(path)).text_content or ""


def extract_pdf_tables(path):
    """pdfplumber로 페이지별 표를 마크다운으로 변환. 표가 없으면 None"""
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
# HWPX: python-hwpx-automation -> python-hwpx -> 섹션 XML
# ---------------------------------------------------------------------------
def version_numbers(version):
    return tuple(int(n) for n in version.split("+")[0].split(".") if n.isdigit())


def hwpx_version_supported(version):
    """python-hwpx 버전이 HWPX_VERSION_RANGE 안인지 확인. 번호를 읽을 수 없는 버전 문자열은 판별하지 않고 통과"""
    found = version_numbers(version)
    low, high = (version_numbers(v) for v in HWPX_VERSION_RANGE)
    return len(found) < 2 or low <= found < high


def parse_hwpx_to_markdown(path):
    """표를 마크다운 표로 내는 1순위 경로"""
    try:
        import hwpx
        if not hwpx_version_supported(hwpx.__version__):
            raise ImportError(f"python-hwpx {hwpx.__version__}은 지원 범위 밖")
        from hwpx_automation.markdown import to_markdown
    except ImportError as exc:
        # 설치 상태가 원인인 실패는 설치 명령을 붙여 알리고 다음 경로로 넘김
        raise RuntimeError(f"{exc}. 설치 명령: python -m pip install {HWPX_PIP_SPEC}") from exc
    return to_markdown(str(path), include_tables=True)


def parse_hwpx_text_extractor(path):
    from hwpx.tools.text_extractor import TextExtractor
    with TextExtractor(str(path)) as extractor:
        return extractor.extract_text(
            paragraph_separator="\n\n", skip_empty=True,
            include_nested=True, object_behavior="skip", preserve_breaks=True,
        )


def parse_hwpx_xml(path):
    """python-hwpx가 모두 실패할 때 섹션 XML을 직접 읽음. 표는 본문 뒤에 모아서 출력"""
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
                    continue  # 표 안 문단은 아래 표 변환에서 처리
                # 하위 문단(글상자 등)의 글자는 그 문단에서 따로 출력되므로 제외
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
    # 현재 파이썬으로 hwp5txt를 실행하여 PATH 설정과 무관하게 같은 환경의 pyhwp를 사용
    # hwp5txt는 UTF-8 바이트를 출력하므로 OS 기본 인코딩과 무관하게 UTF-8로 해독
    cmd = [sys.executable, "-c", "import sys; from hwp5.hwp5txt import main; sys.exit(main())", str(path)]
    result = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace",
                            timeout=HWP5TXT_TIMEOUT_SEC)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip()[-200:] or f"종료 코드 {result.returncode}")
    return result.stdout


def find_rhwp():
    """PATH의 rhwp, 없으면 RHWP_LOCAL_BIN과 cargo install이 실행 파일을 두는 폴더의 rhwp"""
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
    """rhwp로 HWP를 HWPX로 바꾼 뒤 HWPX 엔진 순서로 변환. 표가 마크다운 표로 나온다"""
    rhwp = find_rhwp()
    if not rhwp:
        raise RuntimeError("rhwp 실행 파일 없음")
    with tempfile.TemporaryDirectory() as tmp:
        hwpx_path = Path(tmp) / (Path(path).stem + ".hwpx")
        result = subprocess.run([rhwp, RHWP_HWPX_COMMAND, str(path), str(hwpx_path)],
                                capture_output=True, text=True, timeout=RHWP_TIMEOUT_SEC)
        if result.returncode != 0 or not hwpx_path.exists():
            raise RuntimeError((result.stderr or result.stdout).strip()[-200:] or f"종료 코드 {result.returncode}")
        return run_engine_chain(hwpx_path, HWPX_ENGINES)[0]


# python-hwpx는 HWP 5.0 파일도 열 수 있으므로 표를 마크다운 표로 내는 to_markdown을 먼저 시도
HWP_ENGINES = [
    ("python-hwpx-automation/to_markdown", parse_hwpx_to_markdown),
    ("rhwp/export-hwpx", parse_hwp_rhwp),
    ("pyhwp/hwp5txt", parse_hwp_pyhwp),
]


# ---------------------------------------------------------------------------
# 자막: 시간 정보, 서식 태그, 연속 중복 줄 삭제
# ---------------------------------------------------------------------------
TIMING_LINE = re.compile(r"^\s*([\d:.,]+)\s*-->\s*([\d:.,]+)")
INLINE_TAG = re.compile(r"<[^>]+>")


def parse_captions(path, start, end, timestamps):
    """반환값: (정제된 줄 목록, 사용한 자막 구간 수). 자동 생성 자막의 반복 줄은 직전 줄과 같으면 생략"""
    raw = path.read_text(encoding="utf-8-sig", errors="replace").replace("\r\n", "\n")
    lines, last, cues = [], None, 0
    for block in re.split(r"\n\s*\n", raw):
        rows = block.strip().split("\n")
        timing_idx = next((k for k, r in enumerate(rows) if TIMING_LINE.match(r)), None)
        if timing_idx is None:
            continue  # WEBVTT 머리글, NOTE, STYLE, 번호만 있는 블록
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
# 음성 및 영상: faster-whisper 로컬 전사
# ---------------------------------------------------------------------------
def decode_audio(path):
    """ffmpeg가 있으면 16kHz 모노 PCM 파이프로 디코딩. 없으면 faster-whisper 내장 PyAV 디코더 사용"""
    np = require("numpy", WHISPER_PIP_SPEC)
    if shutil.which("ffmpeg"):
        cmd = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(path),
            "-f", "f32le", "-ar", str(SAMPLE_RATE), "-ac", "1", "-",
        ]
        result = subprocess.run(cmd, capture_output=True, timeout=FFMPEG_TIMEOUT_SEC)
        if result.returncode != 0:
            raise RuntimeError(
                "ffmpeg 디코딩 실패: " + result.stderr.decode("utf-8", errors="replace")[:500]
            )
        audio, decoder = np.frombuffer(result.stdout, dtype=np.float32), "ffmpeg"
    else:
        require("faster_whisper", WHISPER_PIP_SPEC)
        from faster_whisper.audio import decode_audio as pyav_decode
        audio, decoder = pyav_decode(str(path), sampling_rate=SAMPLE_RATE), "pyav"
    if len(audio) == 0:
        raise RuntimeError("디코딩 결과가 비어 있음 (파일 손상 또는 음성 트랙 없음)")
    return audio, decoder


def load_target_audio(path, start, end):
    """디코딩 후 --start, --end 구간만 잘라 반환"""
    audio, decoder = decode_audio(path)
    full_duration = len(audio) / SAMPLE_RATE
    first = int((start or 0.0) * SAMPLE_RATE)
    last = int(end * SAMPLE_RATE) if end is not None else len(audio)
    print(f"[INFO] 디코딩: {path.name} {format_duration(full_duration)} ({decoder})", file=sys.stderr)
    target = audio[first:last]
    if len(target) == 0:
        raise RuntimeError("처리 구간이 비어 있음 (--start, --end 값 확인)")
    return target, full_duration, decoder


def load_whisper(model_size):
    require("faster_whisper", WHISPER_PIP_SPEC)
    from faster_whisper import WhisperModel
    return WhisperModel(model_size, device="cpu", compute_type="int8")


def run_whisper(model, audio, language, beam_size):
    """faster-whisper의 segments는 지연 생성 방식이므로 목록으로 변환해야 전사가 완료됨"""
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
    """녹음 앞뒤의 무음과 잡담을 제외하기 위해 처리 구간 중간에서 시범 구간을 추출"""
    size = min(len(audio), PROBE_SAMPLE_SEC * SAMPLE_RATE)
    first = (len(audio) - size) // 2
    return audio[first:first + size]


def estimate_ranges(probe_model_sec):
    """시범 모델의 예상 시간을 모델 크기 비율로 환산하여 모델별 예상 시간 범위 반환"""
    speed, params = MODEL_RELATIVE_SPEED[PROBE_MODEL], MODEL_PARAMS_M[PROBE_MODEL]
    return {
        model: {
            "min": format_duration(probe_model_sec * speed / MODEL_RELATIVE_SPEED[model]),
            "max": format_duration(probe_model_sec * MODEL_PARAMS_M[model] / params),
        }
        for model in MODEL_CHOICES
    }


def describe_machine():
    """모델 선택 안내에 사용할 CPU 코어 수와 전체 메모리. sysconf가 없는 Windows는 메모리 null"""
    try:
        memory_gb = round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1024 ** 3, 1)
    except (AttributeError, ValueError, OSError):
        memory_gb = None
    return {"cpu_count": os.cpu_count(), "memory_gb": memory_gb}


def probe_media(path, language, beam_size, start, end):
    """시범 구간을 시범 모델로 전사하여 이 기기의 처리 속도를 측정하고 모델별 예상 전사 시간 계산"""
    audio, full_duration, decoder = load_target_audio(path, start, end)
    target_sec = len(audio) / SAMPLE_RATE
    sample = middle_sample(audio)
    sample_sec = len(sample) / SAMPLE_RATE
    model = load_whisper(PROBE_MODEL)
    began = time.perf_counter()  # 모델 내려받기와 불러오기 시간은 측정에서 제외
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
# 웹 주소
# ---------------------------------------------------------------------------
class HtmlTextExtractor(HTMLParser):
    """trafilatura 실패 시 사용하는 단순 본문 추출기"""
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
    """반환값: (본문 마크다운, 엔진명, 제목과 작성자 등 메타데이터)"""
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
        print(f"[INFO] trafilatura 실패: {exc}", file=sys.stderr)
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
# 변환과 저장
# ---------------------------------------------------------------------------
def conversion(kind, engine, text, meta=None, warnings=None, extras=None):
    """변환 결과. extras는 (결과 요약 키, 파일명 접미사, 엔진명, 내용 생성 함수)의 목록"""
    return {"kind": kind, "engine": engine, "text": text, "meta": meta or {},
            "warnings": warnings or [], "extras": extras or []}


def convert_document(path):
    ext = path.suffix.lower()
    if ext == ".zip" and zip_contains_media(path):
        raise ZipMediaError("ZIP 안에 음성 또는 영상 파일이 있음. 압축을 풀어 파일마다 따로 변환")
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
            print("[WARN] pyhwp/hwp5txt 경로로 변환. 표와 그림의 내용이 <표>, <그림>으로 대체됨", file=sys.stderr)
            warnings.append("hwp_table_placeholder")
        return conversion("document", engine, text, warnings=warnings)
    try:
        return conversion("document", "markitdown", parse_markitdown(path))
    except Exception as exc:
        if type(exc).__name__ == "UnsupportedFormatException":
            return None
        raise


def convert_file(path, args):
    """반환값: 변환 결과. 텍스트를 추출할 수 없는 형식이면 None"""
    ext = path.suffix.lower()
    if ext in LEGACY_EXTS:
        return None
    if ext in CAPTION_EXTS:
        lines, cues = parse_captions(path, args.start, args.end, args.timestamps)
        return conversion("captions", "caption_cleaner", "\n\n".join(lines), {"cue_count": cues})
    if ext in MEDIA_EXTS:
        # 전사 구간마다 빈 줄로 나누어야 렌더링 시 구간이 구분되고 --chunk가 문단 단위로 나눔
        lines, meta = transcribe(path, args.model, args.language, args.beam_size,
                                 args.start, args.end, args.timestamps)
        return conversion("media", "faster-whisper", "\n\n".join(lines), meta)
    return convert_document(path)


def save_conversion(conv, source, fmt, stem, args):
    """본문(또는 청크)과 보조 파일을 저장하고 결과 요약을 반환"""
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
            print(f"[WARN] {stem}{suffix} 생성 실패: {exc}", file=sys.stderr)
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
            print(f"[INFO] 내려받기: {local} ({len(resp.content):,} bytes)", file=sys.stderr)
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
# 내려받은 파일 관리
# ---------------------------------------------------------------------------
def list_downloads(out_dir):
    folder = out_dir / DOWNLOAD_SUBDIR
    return [f for f in folder.glob("*") if f.is_file()] if folder.exists() else []


def bundle_downloads(out_dir, zip_name):
    files = list_downloads(out_dir)
    if not files:
        return {"bundled": False, "reason": "내려받은 파일 없음", "file_count": 0}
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
# 명령행
# ---------------------------------------------------------------------------
def build_parser():
    ap = argparse.ArgumentParser(description="입력 자료 1건을 마크다운으로 변환하고 결과 요약을 JSON으로 출력")
    ap.add_argument("source", nargs="?", help="파일 경로 또는 http(s) 주소")
    ap.add_argument("--out-dir", type=Path, default=Path(DEFAULT_OUT_DIR), help="결과 저장 폴더")
    ap.add_argument("--chunk", action="store_true", help="제목과 문단 기준으로 나눈 청크 파일로 저장")
    ap.add_argument("--chunk-size", type=int, default=DEFAULT_CHUNK_SIZE, help="청크 기준 글자 수")
    ap.add_argument("--max-chars", type=int, default=0, help="본문 최대 글자 수 (0은 제한 없음)")
    ap.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT_SEC, help="웹 요청 제한 시간(초)")
    ap.add_argument("--download", action="store_true", help="웹 주소의 원본 파일을 downloads 폴더에 보관")
    ap.add_argument("--start", help="자막과 음성의 처리 시작 시각 (예: 00:10:00)")
    ap.add_argument("--end", help="자막과 음성의 처리 종료 시각 (예: 00:25:00)")
    ap.add_argument("--timestamps", action="store_true", help="자막과 전사 구간 앞에 시각 표기")
    ap.add_argument("--probe", action="store_true", help="음성 시범 전사로 모델별 예상 전사 시간 계산 (음성과 영상 파일 전용)")
    ap.add_argument("--model", default=DEFAULT_MODEL, choices=MODEL_CHOICES, help="Whisper 모델 크기")
    ap.add_argument("--language", default=None, help="음성 언어 코드 (예: ko, en). 미지정 시 자동 감지")
    ap.add_argument("--beam-size", type=int, default=DEFAULT_BEAM_SIZE, help="빔 서치 크기")
    ap.add_argument("--bundle", nargs="?", const=DEFAULT_BUNDLE_NAME, help="downloads 폴더의 파일을 ZIP 파일 1개로 압축")
    ap.add_argument("--clean", action="store_true", help="downloads 폴더의 파일 삭제")
    return ap


def run(args, ap):
    if args.clean:
        return clean_downloads(args.out_dir)
    if args.bundle:
        return bundle_downloads(args.out_dir, args.bundle)
    if not args.source:
        ap.error("source, --bundle, --clean 중 하나 필요")
    if re.match(r"^https?://", args.source, re.IGNORECASE):
        if args.probe:
            ap.error("--probe는 음성과 영상 파일 경로에만 사용")
        return process_url(args.source, args)
    path = Path(args.source)
    if not path.is_file():
        raise FileNotFoundError(f"파일 없음: {path}")
    if args.probe:
        if path.suffix.lower() not in MEDIA_EXTS:
            ap.error("--probe는 음성과 영상 파일 경로에만 사용")
        return probe_media(path, args.language, args.beam_size, args.start, args.end)
    return process_file(path, args)


def main():
    ap = build_parser()
    args = ap.parse_args()
    try:
        args.start, args.end = parse_time_arg(args.start), parse_time_arg(args.end)
    except ValueError:
        ap.error("--start, --end 형식 오류 (예: 00:10:00)")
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
