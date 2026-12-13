#!/usr/bin/env python3
"""md-parser: 문서 파일을 마크다운으로 변환하는 스크립트

엔진
    PDF   markitdown(본문) + pdfplumber(선이 그어진 표, 표가 있을 때만 별도 파일)
    HWPX  python-hwpx-automation to_markdown -> python-hwpx TextExtractor -> BeautifulSoup
          글상자 같은 도형 안 글자가 있으면 TextExtractor 전체 텍스트를 별도 파일로 추가
    HWP   python-hwpx-automation to_markdown -> rhwp로 HWPX 변환 후 HWPX 엔진 -> pyhwp hwp5txt -> olefile 직접 파싱
          hwp5txt 결과에 <표> 또는 <그림> 자리표시가 있으면 olefile 전체 텍스트를 별도 파일로 추가
    음성  faster-whisper 로컬 전사 (ffmpeg 우선, 미설치 시 PyAV 디코딩)
    기타  markitdown

사용법
    python parse.py <입력 파일> <출력.md>
    python parse.py <입력 파일> <출력 폴더> --chunk [--chunk-size 2000]
    python parse.py <음성 또는 영상 파일> --probe [--language ko]
    python parse.py <음성 또는 영상 파일> <출력.md> --model small [--language ko]

본 제품은 한컴의 HWP 문서 파일(.hwp) 공개 문서를 참고하여 개발하였습니다.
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
# 설정값
# ---------------------------------------------------------------------------
DEFAULT_CHUNK_SIZE = 2000
# 제목 단위로 묶은 청크가 기준 크기의 이 배수를 넘으면 문단 단위로 다시 나눔
OVERSIZE_CHUNK_FACTOR = 1.5
HWP5TXT_TIMEOUT_SEC = 60
# rhwp(https://github.com/edwardkim/rhwp)의 HWP -> HWPX 변환 명령. rhwp는 명령 이름이 바뀔 수 있으므로
# 이 이름이 현 버전에 없으면 `rhwp --help`에서 같은 기능의 명령을 찾아 교체 (v0.9.2 확인)
RHWP_HWPX_COMMAND = "export-hwpx"
RHWP_TIMEOUT_SEC = 300

# 음성과 영상은 faster-whisper로 기기 안에서 전사하므로 음성 데이터가 외부로 전송되지 않음
MEDIA_EXTENSIONS = {
    ".ogg", ".opus", ".m4a", ".aac", ".mp3", ".wav", ".flac",
    ".wma", ".webm", ".amr", ".mp4", ".mkv", ".avi", ".mov",
}

# pyhwp hwp5txt는 표와 도형을 이 문자열로 바꾸고 내용을 출력하지 않음
HWP5TXT_PLACEHOLDERS = ("<표>", "<그림>")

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

# HWP 5.0 공개 문서 기준 상수
HWPTAG_PARA_TEXT = 67                 # HWPTAG_BEGIN(16) + 51
HWP_RECORD_SIZE_EXTENDED = 0xFFF      # 크기 필드가 이 값이면 뒤따르는 4바이트가 실제 크기
HWP_FLAG_COMPRESSED = 0x1
HWP_FLAG_PASSWORD = 0x2
HWP_FLAG_DISTRIBUTION = 0x4
HWP_CONTROL_WCHARS = 8                # 인라인 및 확장 제어 문자가 차지하는 WCHAR 수
HWP_SINGLE_WCHAR_CONTROLS = {0, 10, 13, 24, 25, 26, 27, 28, 29, 30, 31}
HWP_CONTROL_TO_TEXT = {9: "\t", 10: "\n", 24: "-", 30: " ", 31: " "}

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


# ---------------------------------------------------------------------------
# 포맷 판별
# ---------------------------------------------------------------------------
def detect_format(filepath: str) -> str:
    ext = Path(filepath).suffix.lower()
    if ext in (".pdf", ".hwp", ".hwpx"):
        return ext.lstrip(".")
    if ext in MEDIA_EXTENSIONS:
        return "media"
    # 나머지는 markitdown이 지원 여부를 판단하고 미지원이면 오류를 반환
    return "markitdown"


def zip_contains_media(filepath: str) -> bool:
    # markitdown은 zip 안의 음성을 SpeechRecognition이 설치된 환경에서 Google로 전송하므로 zip 안의 음성은 개별 변환 대상
    path = Path(filepath)
    if path.suffix.lower() == ".zip" and zipfile.is_zipfile(filepath):
        with zipfile.ZipFile(filepath) as zf:
            return any(Path(n).suffix.lower() in MEDIA_EXTENSIONS for n in zf.namelist())
    return False


# ---------------------------------------------------------------------------
# 엔진 연쇄 실행: 빈 결과도 실패로 보고 다음 엔진으로 넘어감
# ---------------------------------------------------------------------------
def run_engine_chain(filepath: str, engines: list, fallback_note: str = "") -> tuple:
    """엔진을 순서대로 시도. fallback_note가 있으면 1순위가 아닌 엔진의 결과에 [WARN] 줄을 출력"""
    errors, raised = [], False
    for name, engine in engines:
        try:
            text = engine(filepath)
            if text and text.strip():
                if errors and fallback_note:
                    print(f"[WARN] {name} 경로로 변환 (1순위 {errors[0]}). {fallback_note}", file=sys.stderr)
                return text, name
            errors.append(f"{name}: 빈 결과")
        except Exception as e:
            errors.append(f"{name}: {e}")
            raised = True
        print(f"[INFO] {errors[-1]} -> 다음 엔진으로 전환", file=sys.stderr)
    # 모든 엔진이 오류 없이 빈 결과를 냈다면 원본이 비어 있는 문서로 봄
    if not raised:
        return "", engines[0][0]
    raise RuntimeError(" / ".join(errors))


# ---------------------------------------------------------------------------
# markitdown (PDF 본문 및 기타 포맷)
# ---------------------------------------------------------------------------
def parse_with_markitdown(filepath: str) -> str:
    from markitdown import MarkItDown
    result = MarkItDown(enable_plugins=False).convert(filepath)
    return result.text_content or ""


# ---------------------------------------------------------------------------
# PDF 표: pdfplumber
# ---------------------------------------------------------------------------
def extract_pdf_tables(filepath: str) -> Optional[str]:
    """표가 없으면 None을 반환"""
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
    """python-hwpx 버전이 HWPX_VERSION_RANGE 안인지 확인. 번호를 읽을 수 없는 버전 문자열은 판별하지 않고 통과"""
    found = version_numbers(version)
    low, high = (version_numbers(v) for v in HWPX_VERSION_RANGE)
    return len(found) < 2 or low <= found < high


def parse_hwpx_to_markdown(filepath: str) -> str:
    """표를 마크다운 표로 내는 1순위 경로"""
    try:
        import hwpx
        if not hwpx_version_supported(hwpx.__version__):
            raise ImportError(f"python-hwpx {hwpx.__version__}은 지원 범위 밖")
        from hwpx_automation.markdown import to_markdown
    except ImportError as e:
        # 설치 상태가 원인인 실패는 설치 명령을 붙여 알리고 다음 경로로 넘김
        raise RuntimeError(f"{e}. 설치 명령: pip install {HWPX_PIP_SPEC}") from e
    return to_markdown(filepath, include_tables=True)


def parse_hwpx_text_extractor(filepath: str) -> str:
    from hwpx.tools.text_extractor import TextExtractor
    with TextExtractor(filepath) as ext:
        return ext.extract_text(
            paragraph_separator="\n\n", skip_empty=True,
            include_nested=True, object_behavior="skip", preserve_breaks=True,
        )


def parse_hwpx_xml(filepath: str) -> str:
    """python-hwpx가 모두 실패할 때 section XML을 직접 읽음. 표는 본문 뒤에 모아서 출력"""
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
                    continue  # 표 안 문단은 아래 표 변환에서 처리
                # 하위 문단(글상자 등)의 글자는 그 문단에서 따로 출력되므로 제외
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
# HWP: pyhwp -> olefile 직접 파싱
# ---------------------------------------------------------------------------
def parse_hwp_pyhwp(filepath: str) -> str:
    # 현재 파이썬으로 hwp5txt를 실행하여 PATH 설정과 무관하게 동일 환경의 pyhwp를 사용
    # hwp5txt는 UTF-8 바이트를 출력하므로 OS 기본 인코딩과 무관하게 UTF-8로 해독
    cmd = [sys.executable, "-c",
           "import sys; from hwp5.hwp5txt import main; sys.exit(main())", filepath]
    result = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace",
                            timeout=HWP5TXT_TIMEOUT_SEC)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"종료 코드 {result.returncode}")
    return result.stdout


def parse_hwp_olefile(filepath: str) -> str:
    """BodyText 섹션의 문단 텍스트 레코드를 HWP 5.0 공개 문서 구조대로 읽음"""
    import olefile
    with olefile.OleFileIO(filepath) as ole:
        if not ole.exists("FileHeader"):
            raise ValueError("HWP 5.0 문서가 아님")
        flags = struct.unpack_from("<I", ole.openstream("FileHeader").read(), 36)[0]
        if flags & HWP_FLAG_PASSWORD:
            raise ValueError("암호가 설정된 문서")
        if flags & HWP_FLAG_DISTRIBUTION:
            raise ValueError("배포용 문서라서 본문이 암호화되어 있음")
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
    """레코드 헤더는 태그 10비트, 레벨 10비트, 크기 12비트로 구성"""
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
    """제어 문자(0-31)는 종류에 따라 1 또는 8 WCHAR를 차지하므로 그만큼 건너뜀"""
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
    """PATH의 rhwp, 없으면 cargo install이 실행 파일을 두는 폴더의 rhwp"""
    found = shutil.which("rhwp")
    if found:
        return found
    roots = (os.environ.get("CARGO_INSTALL_ROOT"), os.environ.get("CARGO_HOME"), os.path.expanduser("~/.cargo"))
    for cand in (Path(root) / "bin" / name for root in roots if root for name in ("rhwp", "rhwp.exe")):
        if cand.is_file() and os.access(cand, os.X_OK):
            return str(cand)
    return None


def parse_hwp_rhwp(filepath: str) -> str:
    """rhwp로 HWP를 HWPX로 바꾼 뒤 HWPX 엔진 순서로 변환. 표가 마크다운 표로 나온다"""
    rhwp = find_rhwp()
    if not rhwp:
        raise RuntimeError("rhwp 실행 파일 없음")
    with tempfile.TemporaryDirectory() as tmp:
        hwpx_path = Path(tmp) / (Path(filepath).stem + ".hwpx")
        result = subprocess.run([rhwp, RHWP_HWPX_COMMAND, filepath, str(hwpx_path)],
                                capture_output=True, text=True, timeout=RHWP_TIMEOUT_SEC)
        if result.returncode != 0 or not hwpx_path.exists():
            raise RuntimeError((result.stderr or result.stdout).strip()[-200:] or f"종료 코드 {result.returncode}")
        return run_engine_chain(str(hwpx_path), HWPX_ENGINES)[0]


# python-hwpx는 HWP 5.0 파일도 열 수 있으므로 표를 마크다운 표로 내는 to_markdown을 먼저 시도
HWP_ENGINES = [
    ("python-hwpx-automation/to_markdown", parse_hwpx_to_markdown),
    ("rhwp/export-hwpx", parse_hwp_rhwp),
    ("pyhwp/hwp5txt", parse_hwp_pyhwp),
    ("olefile", parse_hwp_olefile),
]


# ---------------------------------------------------------------------------
# 음성 및 영상: faster-whisper 로컬 전사
# ---------------------------------------------------------------------------
class MissingDependency(Exception):
    """음성 전사 패키지 미설치. 설치 명령을 그대로 안내하기 위해 별도 예외로 분리"""


def require(module_name: str, pip_spec: str):
    try:
        return importlib.import_module(module_name)
    except ImportError as exc:
        raise MissingDependency(pip_spec) from exc


def format_duration(seconds: float) -> str:
    h, m, s = int(seconds // 3600), int(seconds % 3600 // 60), int(seconds % 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def parse_time_arg(value: Optional[str]) -> Optional[float]:
    """'600', '10:00', '00:10:00', '00:10:00.5' 형식을 초 단위로 변환"""
    if value is None:
        return None
    parts = [float(p) for p in value.replace(",", ".").split(":")]
    seconds = 0.0
    for part in parts:
        seconds = seconds * 60 + part
    return seconds


def decode_audio(path: Path) -> tuple:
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


def load_target_audio(path: Path, start: Optional[float], end: Optional[float]) -> tuple:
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


def load_whisper(model_size: str):
    require("faster_whisper", WHISPER_PIP_SPEC)
    from faster_whisper import WhisperModel
    return WhisperModel(model_size, device="cpu", compute_type="int8")


def run_whisper(model, audio, language: Optional[str], beam_size: int) -> tuple:
    """faster-whisper의 segments는 지연 생성 방식이므로 목록으로 변환해야 전사가 완료됨"""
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
    """전사 구간마다 빈 줄로 나누어 마크다운 문단으로 만듦. 문단이어야 렌더링 시 구간이 구분되고 --chunk가 문단 단위로 나눔"""
    lines, meta = transcribe(Path(filepath), args.model, args.language, args.beam_size,
                             args.start, args.end, args.timestamps)
    return "\n\n".join(lines), "faster-whisper", meta


def middle_sample(audio):
    """녹음 앞뒤의 무음과 잡담을 제외하기 위해 처리 구간 중간에서 시범 구간을 추출"""
    size = min(len(audio), PROBE_SAMPLE_SEC * SAMPLE_RATE)
    first = (len(audio) - size) // 2
    return audio[first:first + size]


def estimate_ranges(probe_model_sec: float) -> dict:
    """시범 모델의 예상 시간을 모델 크기 비율로 환산하여 모델별 예상 시간 범위 반환"""
    speed, params = MODEL_RELATIVE_SPEED[PROBE_MODEL], MODEL_PARAMS_M[PROBE_MODEL]
    return {
        model: {
            "min": format_duration(probe_model_sec * speed / MODEL_RELATIVE_SPEED[model]),
            "max": format_duration(probe_model_sec * MODEL_PARAMS_M[model] / params),
        }
        for model in MODEL_CHOICES
    }


def describe_machine() -> dict:
    """모델 선택 안내에 사용할 CPU 코어 수와 전체 메모리. sysconf가 없는 Windows는 메모리 null"""
    try:
        memory_gb = round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1024 ** 3, 1)
    except (AttributeError, ValueError, OSError):
        memory_gb = None
    return {"cpu_count": os.cpu_count(), "memory_gb": memory_gb}


def probe_media(path: Path, language: Optional[str], beam_size: int,
                start: Optional[float], end: Optional[float]) -> dict:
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
# 마크다운 표 변환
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
# 후처리, 메타데이터, 청크
# ---------------------------------------------------------------------------
def postprocess(text: str) -> str:
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    # 줄 앞 들여쓰기는 목록 계층과 코드 블록을 결정하므로 유지하고 글자 사이 공백만 줄임
    text = re.sub(r"(?<=\S)[^\S\n]{2,}", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def build_metadata(source: str, fmt: str, engine: str, char_count: int,
                   chunk_idx: Optional[int] = None, total: Optional[int] = None,
                   extra: Optional[dict] = None) -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    # 파일명에 콜론 등이 있어도 YAML이 깨지지 않도록 JSON 문자열로 기록
    lines = ["---", f"source: {json.dumps(source, ensure_ascii=False)}", f"format: {fmt}",
             f"parsed_at: {now}", f"engine: {engine}", f"char_count: {char_count}"]
    # 음성 전사 정보(길이, 감지 언어, 모델 등). 시각 문자열의 콜론 때문에 JSON 문자열로 기록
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
# 파일 쓰기
# ---------------------------------------------------------------------------
def write_md(path: Path, metadata: str, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(metadata + "\n\n" + body, encoding="utf-8")
    print(f"[INFO] 저장: {path}")


def write_extra_file(out_dir: Path, name: str, src: str, ext: str,
                     engine: str, producer: Callable[[], Optional[str]]) -> None:
    """본문 파일과 별도로 보조 파일(PDF 표, HWP와 HWPX 전체 텍스트)을 내용이 있을 때만 생성"""
    try:
        content = producer()
    except Exception as e:
        print(f"[WARN] {name} 생성 실패: {e}", file=sys.stderr)
        return
    if not content or not content.strip():
        print(f"[INFO] {name} 내용 없음 (파일 미생성)")
        return
    content = postprocess(content)
    write_md(out_dir / name, build_metadata(src, ext, engine, len(content)), content)


# ---------------------------------------------------------------------------
# 메인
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
    """패키지 미설치는 설치 명령을, 그 밖의 오류는 원인을 출력하고 종료"""
    if isinstance(error, MissingDependency):
        print(f"[ERROR] 음성 전사 패키지 미설치. 설치 명령: python -m pip install {error}", file=sys.stderr)
    else:
        print(f"[ERROR] 파싱 실패: {error}", file=sys.stderr)
    sys.exit(1)


def main() -> None:
    ap = argparse.ArgumentParser(description="문서 파일을 마크다운으로 변환")
    ap.add_argument("input", help="입력 파일 경로")
    ap.add_argument("output", nargs="?",
                    help="출력 .md 파일 경로 (--chunk 사용 시 출력 폴더, --probe 사용 시 생략)")
    ap.add_argument("--chunk", action="store_true", help="제목과 문단 기준으로 나누어 저장")
    ap.add_argument("--chunk-size", type=int, default=DEFAULT_CHUNK_SIZE, help="청크 기준 글자 수")
    ap.add_argument("--probe", action="store_true",
                    help="음성 시범 전사로 모델별 예상 전사 시간 계산 (음성과 영상 전용)")
    ap.add_argument("--model", default=DEFAULT_MODEL, choices=MODEL_CHOICES, help="Whisper 모델 크기")
    ap.add_argument("--language", default=None, help="음성 언어 코드 (예: ko, en). 미지정 시 자동 감지")
    ap.add_argument("--beam-size", type=int, default=DEFAULT_BEAM_SIZE, help="빔 서치 크기")
    ap.add_argument("--start", help="음성 처리 시작 시각 (예: 00:10:00)")
    ap.add_argument("--end", help="음성 처리 종료 시각 (예: 00:25:00)")
    ap.add_argument("--timestamps", action="store_true", help="전사 구간 앞에 시각 표기")
    args = ap.parse_args()
    try:
        args.start, args.end = parse_time_arg(args.start), parse_time_arg(args.end)
    except ValueError:
        ap.error("--start, --end 형식 오류 (예: 00:10:00)")

    src_path = Path(args.input)
    if not src_path.is_file():
        print(f"[ERROR] 파일 없음: {args.input}", file=sys.stderr)
        sys.exit(1)
    if zip_contains_media(args.input):
        print("[ERROR] ZIP 안에 음성 또는 영상 파일이 있음. 압축을 풀어 파일마다 따로 변환", file=sys.stderr)
        sys.exit(2)

    fmt = detect_format(args.input)
    if args.probe:
        if fmt != "media":
            ap.error("--probe는 음성과 영상 파일에만 사용")
        try:
            result = probe_media(src_path, args.language, args.beam_size, args.start, args.end)
        except Exception as e:
            exit_with_error(e)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    if not args.output:
        ap.error("출력 경로 필요 (--probe 사용 시에만 생략)")

    src, stem = src_path.name, src_path.stem
    ext = src_path.suffix.lower().lstrip(".")
    print(f"[INFO] 입력: {src} | 포맷: {fmt}")

    media_meta = None
    try:
        if fmt == "media":
            text, engine, media_meta = transcribe_to_markdown(args.input, args)
        else:
            text, engine = parse(args.input, fmt)
    except Exception as e:
        exit_with_error(e)

    text = postprocess(text)
    print(f"[INFO] 엔진: {engine} | 글자 수: {len(text):,}")
    if not text:
        print("[WARN] 텍스트 미추출", file=sys.stderr)

    if args.chunk:
        out_dir = Path(args.output)
        chunks = chunk_by_heading(text, args.chunk_size)
        print(f"[INFO] 청크: {len(chunks)}개")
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

    print("[INFO] 완료")


if __name__ == "__main__":
    main()
