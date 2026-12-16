#!/usr/bin/env python3
"""기획 및 리서치용 자료 수집 스크립트 (paper-trail)

용도
    교육 및 연구 목적의 문헌 수집. 상시 스크래핑 서비스, 검색 결과 재판매, 대량 마케팅, 모델 개발을 위한
    대량 데이터 수집 등 이와 유사한 작업에는 활용할 수 없음

하위 명령
    search   웹 및 뉴스 검색, 문서 파일 검색, 결과 본문 보강, 문서 파일 자동 내려받기
    images   이미지 검색 및 내려받기
    videos   동영상 검색 (검색 결과의 메타데이터만 기록)
    scholar  OpenAlex 학술 문헌 검색, 공개 PDF 내려받기
    fetch    지정 주소의 웹 본문 추출 또는 파일 내려받기
    rename   내려받은 파일의 이름 변경 및 수집 목록 동기화
    bundle   수집 파일을 zip 파일 1개로 묶기

출력
    stdout     결과 JSON
    stderr     진행 상황과 경고
    작업 폴더  docs/, images/, pages/, index.json, index.md

사용 예
    python paper_trail.py search -q "반도체 산업 전망" --region kr-kr,wt-wt
    python paper_trail.py search -q "반도체 산업 전망 보고서" --docs --doc-formats pdf,office,hwp
    python paper_trail.py search -q "반도체 수출" -t news -tl w
    python paper_trail.py images -q "스마트시티 개념도" --license-image Share
    python paper_trail.py scholar -q "semiconductor industrial policy" --from-year 2020 --download-oa
    python paper_trail.py fetch -u "https://example.org/report.pdf" --rename "발행기관(2025)_보고서명.pdf"
    python paper_trail.py rename --file docs/report.pdf --to "발행기관(2025)_보고서명.pdf"
    python paper_trail.py bundle --name 반도체_자료수집

SPDX-License-Identifier: GPL-3.0-or-later
"""

import argparse
import hashlib
import importlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import zipfile
from datetime import datetime, timezone
from enum import Enum
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from urllib.robotparser import RobotFileParser

# ---------------------------------------------------------------------------
# 설정값
# ---------------------------------------------------------------------------
VERSION = "1.0.0"
PRODUCT_TOKEN = "paper-trail"  # 요청 식별 문자열과 robots.txt 판정에 쓰는 이름
OUT_DIR_ENV = "PAPER_TRAIL_DIR"
DEFAULT_OUT_DIR = "paper-trail"
CONTACT_ENV = "PAPER_TRAIL_CONTACT"  # 식별 문자열에 붙일 연락처(이메일, 웹 주소 등)
OPENALEX_KEY_ENV = "OPENALEX_API_KEY"
OPENALEX_WORKS_URL = "https://api.openalex.org/works"
SUBDIR_DOCS, SUBDIR_IMAGES, SUBDIR_PAGES = "docs", "images", "pages"
INDEX_JSON, INDEX_MD = "index.json", "index.md"

PRIMARY_BACKEND = "duckduckgo"
# 1순위 엔진이 실패할 때 대체 후보에서 빼는 ddgs 엔진 이름. 배포 시점의 자동 수집 정책과 자료 품질 기준으로 정한 목록이며
# 사용 환경의 정책에 맞게 조정한다. 실행 시점 엔진 목록에 없는 이름은 영향 없음
EXCLUDED_BACKENDS = frozenset({"yahoo", "mojeek", "wikipedia", "grokipedia", "annasarchive"})

SEARCH_INTERVAL_SEC = 2.0  # 검색 호출 사이의 최소 간격. 검색 서비스의 부하를 줄이기 위함
DEFAULT_HOST_INTERVAL_SEC = 1.0  # 같은 호스트에 보내는 요청 사이의 최소 간격
SEARCH_TIMEOUT_SEC = 10
ROBOTS_TIMEOUT_SEC = 10
ENRICH_TIMEOUT_SEC = 8
FETCH_TIMEOUT_SEC = 15
DOWNLOAD_TIMEOUT_SEC = 30
IMAGE_TIMEOUT_SEC = 10
HWP5TXT_TIMEOUT_SEC = 60

ENRICH_CHARS = 1500  # 결과 1건당 본문 보강 글자 수 기본값
INDEX_PREVIEW_CHARS = 3000  # 수집 목록에 싣는 본문 미리보기 상한
MIN_WEB_TEXT_CHARS = 50  # 이보다 짧은 본문 추출 결과는 실패로 보고 단순 추출로 대체
MIN_DOC_TEXT_CHARS = 10  # 이보다 짧은 문서 추출 결과는 스캔본 등으로 판단
MAX_IMAGE_BYTES = 10 * 1024 * 1024
MAX_FILENAME_CHARS = 150
MIN_RESULTS_PER_REGION = 5  # 여러 지역 검색 시 지역당 최소 결과 수
MIN_RESULTS_PER_DOC_QUERY = 3  # 문서 검색 시 쿼리당 최소 결과 수
TRUNCATION_MARK = "\n\n[... 이하 생략 ...]"

DEFAULTS_MAX = {"text": 10, "news": 10, "images": 10, "videos": 5, "scholar": 10}
TIMELIMIT_BY_TYPE = {"text": "dwmy", "news": "dwm", "images": "dwmy", "videos": "dwm"}
REGION_PATTERN = re.compile(r"^[a-z]{2}-[a-z]{2}$")
DOC_QUERY_TEMPLATES = {
    "pdf": "{q} filetype:pdf",
    "office": "{q} docx xlsx pptx csv",
    "hwp": "{q} hwp",
}
DEFAULT_DOC_FORMATS = "pdf,office"

HTML_ACCEPT = "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
HTML_TYPES = ("text/html", "application/xhtml+xml")
PDF_SIGNATURE = b"%PDF"  # PDF 파일의 첫 바이트. 주소가 .pdf여도 이 서명이 없으면 안내 페이지 등으로 판단
# (확장자, 텍스트 추출 가능 여부)
MIME_MAP = {
    "application/pdf": (".pdf", True),
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": (".docx", True),
    "application/msword": (".doc", False),
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": (".xlsx", True),
    "application/vnd.ms-excel": (".xls", False),
    "application/vnd.openxmlformats-officedocument.presentationml.presentation": (".pptx", True),
    "application/vnd.ms-powerpoint": (".ppt", False),
    "text/csv": (".csv", True),
    "application/zip": (".zip", False),
    "application/x-hwp": (".hwp", True),
    "application/haansofthwp": (".hwp", True),
    "application/vnd.hancom.hwpx": (".hwpx", True),
}
DOC_EXTENSIONS = {".pdf", ".docx", ".doc", ".xlsx", ".xls", ".pptx", ".ppt", ".csv", ".hwp", ".hwpx", ".zip"}
EXTRACTABLE = {".pdf", ".docx", ".xlsx", ".pptx", ".csv", ".hwpx", ".hwp"}
IMAGE_EXT_BY_TYPE = {
    "image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp",
    "image/gif": ".gif", "image/svg+xml": ".svg", "image/bmp": ".bmp",
}

PIP_CORE = "ddgs httpx trafilatura"
PIP_MARKITDOWN = '"markitdown[pdf,docx,pptx,xlsx]"'
PIP_HWPX = "python-hwpx"
PIP_HWP = "pyhwp six"


class Reason(str, Enum):
    """미수집 사유. 수집 목록과 결과 JSON에 같은 값으로 기록"""
    ROBOTS_DISALLOWED = "robots_disallowed"
    HTTP_ERROR = "http_error"
    NETWORK_ERROR = "network_error"
    UNSUPPORTED_CONTENT = "unsupported_content"
    TOO_LARGE = "too_large"
    TEXT_EMPTY = "text_empty"
    EXTRACT_FAILED = "extract_failed"
    MISSING_DEPENDENCY = "missing_dependency"


LABELS = {
    "title": "수집 목록",
    "table_header": "| 항목 | 내용 |",
    "updated": "갱신",
    "records_fmt": "기록 {n}건",
    "results_fmt": "{n}건",
    "all_period": "전체",
    "period_codes": {"d": "최근 1일", "w": "최근 1주", "m": "최근 1개월", "y": "최근 1년"},
    "no_results": "검색 결과를 받지 못함",
    "type": {"text": "웹", "news": "뉴스", "docs": "문서", "images": "이미지", "videos": "동영상",
             "scholar": "학술 문헌", "fetch": "지정 주소"},
    "region": "지역",
    "period": "기간",
    "safesearch": "세이프서치",
    "access": {"follow": "robots.txt 준수", "record": "robots.txt 확인 결과 기록"},
    "fields": {"url": "URL", "source": "출처", "date": "날짜", "authors": "저자", "doi": "DOI",
               "file_type": "파일 유형", "saved": "저장 파일", "size": "크기", "image": "이미지 주소",
               "duration": "재생시간", "views": "조회수", "cited_by": "피인용", "oa_url": "공개 원문",
               "robots": "robots.txt", "reason": "미수집 사유"},
    "robots_disallowed_note": "자동 수집 비허용으로 표시됨",
    "body": "본문",
    "reasons": {
        Reason.ROBOTS_DISALLOWED: "사이트의 자동 수집 비허용(robots.txt)",
        Reason.HTTP_ERROR: "HTTP 오류",
        Reason.NETWORK_ERROR: "연결 실패 또는 시간 초과",
        Reason.UNSUPPORTED_CONTENT: "지원하지 않는 형식",
        Reason.TOO_LARGE: "크기 상한 초과",
        Reason.TEXT_EMPTY: "추출 텍스트 없음(스캔본, 자바스크립트로 내용을 표시하는 페이지 등)",
        Reason.EXTRACT_FAILED: "텍스트 추출 오류",
        Reason.MISSING_DEPENDENCY: "추출 패키지 미설치",
    },
}


# ---------------------------------------------------------------------------
# 공통 유틸리티
# ---------------------------------------------------------------------------
class MissingDependency(Exception):
    """패키지 미설치. 실행 환경을 바꾸지 않도록 설치하지 않고 설치 명령만 보고"""


def require(module_name, pip_spec):
    try:
        return importlib.import_module(module_name)
    except ImportError as exc:
        raise MissingDependency(pip_spec) from exc


def log(message):
    print(message, file=sys.stderr)


def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def truncate(text, max_chars):
    if max_chars > 0 and len(text) > max_chars:
        return text[:max_chars] + TRUNCATION_MARK
    return text


def sanitize_filename(name):
    """운영체제가 허용하지 않는 문자를 밑줄로 바꾸고 길이를 제한. 확장자는 유지"""
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).strip().rstrip(". ")
    stem, suffix = os.path.splitext(name)
    # 길이를 자른 뒤 끝에 남는 공백과 마침표는 일부 운영체제에서 파일 이름 오류를 일으키므로 제거
    stem = stem[:MAX_FILENAME_CHARS - len(suffix)].rstrip(" ._")
    return (stem + suffix) or "file"


def safe_slug(text, max_len):
    text = re.sub(r"[^\w\s가-힣]", "", text or "")
    text = re.sub(r"\s+", "_", text.strip())
    return text[:max_len]


def unique_path(directory, filename):
    """같은 이름의 파일을 덮어쓰지 않도록 번호를 붙인 경로를 반환"""
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / sanitize_filename(filename)
    stem, suffix, n = path.stem, path.suffix, 1
    while path.exists():
        path = directory / f"{stem}_{n}{suffix}"
        n += 1
    return path


def url_path_ext(url):
    path = unquote(urlsplit(url).path).lower()
    for ext in sorted(DOC_EXTENSIONS, key=len, reverse=True):
        if path.endswith(ext):
            return ext
    return None


def detect_doc_type(url, content_type=""):
    """반환값: (확장자, 텍스트 추출 가능 여부). 문서가 아니면 (None, False)"""
    mime = content_type.lower().split(";")[0].strip()
    if mime in MIME_MAP:
        return MIME_MAP[mime]
    ext = url_path_ext(url)
    if ext:
        return ext, ext in EXTRACTABLE
    return None, False


def classify_response(url, content_type, content):
    """응답의 문서 형식 판별. HTML 응답과 PDF 서명이 없는 .pdf 응답은 안내 페이지 등으로 보고 문서에서 제외"""
    mime = content_type.lower().split(";")[0].strip()
    if mime in HTML_TYPES:
        return None, False
    ext, extractable = detect_doc_type(url, content_type)
    if ext == ".pdf" and not content.lstrip()[:len(PDF_SIGNATURE)] == PDF_SIGNATURE:
        return None, False
    return ext, extractable


def filename_from_url(url, ext):
    base = Path(unquote(urlsplit(url).path)).name
    if not base:
        return f"document_{hashlib.md5(url.encode()).hexdigest()[:8]}{ext}"
    return base if base.lower().endswith(ext) else base + ext


def build_known_files(out_dir):
    """수집 목록에 기록된 저장 파일의 해시와 경로. 같은 내용의 파일을 다시 저장하지 않기 위함"""
    known = {}
    for entry in load_index(out_dir)["records"]:
        for record in entry.get("results", []):
            if record.get("sha256") and record.get("saved") and (out_dir / record["saved"]).is_file():
                known[record["sha256"]] = record["saved"]
    return known


def store_file(out_dir, subdir, filename, content, known):
    """내용이 같은 파일이 이미 있으면 그 경로를 반환하고 없으면 새로 저장. 반환값: (상대 경로, 해시, 기존 파일 여부)"""
    digest = hashlib.sha256(content).hexdigest()
    if digest in known:
        log(f"[SKIP] 같은 내용의 파일 있음: {known[digest]}")
        return known[digest], digest, True
    path = unique_path(out_dir / subdir, filename)
    path.write_bytes(content)
    rel = relative_to_out(out_dir, path)
    known[digest] = rel
    log(f"[DOWNLOAD] {path.name} ({len(content):,} bytes)")
    return rel, digest, False


def resolve_out_dir(value):
    return Path(value or os.environ.get(OUT_DIR_ENV) or DEFAULT_OUT_DIR).resolve()


def relative_to_out(out_dir, path):
    return Path(path).resolve().relative_to(out_dir).as_posix()


# ---------------------------------------------------------------------------
# 접근 설정: 식별 문자열, robots.txt 적용 방식, 호스트별 요청 간격
# ---------------------------------------------------------------------------
def default_user_agent(httpx_version):
    contact = os.environ.get(CONTACT_ENV, "").strip()
    middle = f" (+{contact})" if contact else ""
    return f"{PRODUCT_TOKEN}/{VERSION}{middle} httpx/{httpx_version}"


class AccessPolicy:
    """모든 웹 요청이 거치는 접근 설정. 기본값은 스킬 식별 문자열, robots.txt 준수, 호스트별 요청 간격"""

    def __init__(self, user_agent, robots_mode, interval, accept_language):
        self.httpx = require("httpx", "httpx")
        self.user_agent = user_agent or default_user_agent(self.httpx.__version__)
        headers = {"User-Agent": self.user_agent}
        if accept_language:
            headers["Accept-Language"] = accept_language
        self.client = self.httpx.Client(headers=headers, follow_redirects=True)
        self.robots_mode = robots_mode
        self.interval = interval
        self._robots = {}
        self._last_request = {}

    def describe(self):
        return {"user_agent": self.user_agent, "robots": self.robots_mode, "interval_sec": self.interval}

    def _wait_turn(self, url):
        host = urlsplit(url).netloc
        elapsed = time.monotonic() - self._last_request.get(host, 0.0)
        if elapsed < self.interval:
            time.sleep(self.interval - elapsed)
        self._last_request[host] = time.monotonic()

    def _load_robots(self, root):
        """RFC 9309 기준: 4xx는 제한 없음, 서버 오류와 연결 실패는 전체 비허용으로 처리"""
        parser = RobotFileParser()
        try:
            self._wait_turn(root)
            resp = self.client.get(root + "/robots.txt", timeout=ROBOTS_TIMEOUT_SEC)
            status, text = resp.status_code, resp.text
        except Exception as exc:  # noqa: BLE001 연결 계열 오류를 모두 같은 규칙으로 처리
            log(f"[INFO] robots.txt 확인 실패 {root}: {exc}")
            status, text = None, ""
        if status == 200:
            parser.parse(text.splitlines())
        elif status is not None and 400 <= status < 500:
            parser.parse([])
        else:
            parser.parse(["User-agent: *", "Disallow: /"])
        return parser

    def robots_allows(self, url):
        parts = urlsplit(url)
        root = f"{parts.scheme}://{parts.netloc}"
        if root not in self._robots:
            self._robots[root] = self._load_robots(root)
        return self._robots[root].can_fetch(PRODUCT_TOKEN, url)

    def screen(self, url, record):
        """요청 전 확인. 진행 불가면 Reason을 반환하고 record에 robots.txt 확인 결과를 기록"""
        allowed = self.robots_allows(url)
        if not allowed:
            record["robots"] = "disallowed"
            if self.robots_mode == "follow":
                return Reason.ROBOTS_DISALLOWED
        return None

    def get(self, url, timeout, accept=None, params=None):
        self._wait_turn(url)
        headers = {"Accept": accept} if accept else None
        resp = self.client.get(url, timeout=timeout, headers=headers, params=params)
        resp.raise_for_status()
        return resp

    def classify_error(self, exc):
        if isinstance(exc, self.httpx.HTTPStatusError):
            return Reason.HTTP_ERROR, exc.response.status_code
        return Reason.NETWORK_ERROR, None


def mark_failure(record, reason, status=None):
    record["reason"] = reason.value
    if status:
        record["status_code"] = status


# ---------------------------------------------------------------------------
# 본문과 문서 텍스트 추출
# ---------------------------------------------------------------------------
class HtmlTextExtractor(HTMLParser):
    """trafilatura가 본문을 찾지 못할 때 쓰는 단순 추출기"""
    SKIP = frozenset({"script", "style", "nav", "header", "footer", "noscript", "svg", "iframe"})
    BLOCK = frozenset({"p", "div", "h1", "h2", "h3", "h4", "h5", "h6", "li", "tr", "br", "article", "section"})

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


def extract_web_page(page_html, url):
    """반환값: (본문 마크다운, 메타데이터). 메타데이터는 title, author, date, site"""
    trafilatura = require("trafilatura", "trafilatura")
    fallback = HtmlTextExtractor()
    try:
        fallback.feed(page_html)
    except Exception:  # noqa: BLE001 깨진 HTML도 가능한 범위까지만 읽음
        pass
    text = None
    try:
        text = trafilatura.extract(page_html, include_comments=False, include_tables=True,
                                   output_format="markdown")
    except Exception as exc:  # noqa: BLE001
        log(f"[INFO] 본문 추출 실패, 단순 추출로 대체: {exc}")
    if not text or len(text.strip()) <= MIN_WEB_TEXT_CHARS:
        text = fallback.text()
    meta = {"title": fallback.title or None}
    try:
        found = trafilatura.extract_metadata(page_html, default_url=url)
        if found:
            meta.update({"title": found.title or meta["title"], "author": found.author,
                         "date": found.date, "site": found.sitename})
    except Exception:  # noqa: BLE001 메타데이터는 보조 정보이므로 실패해도 진행
        pass
    return text or "", {k: v for k, v in meta.items() if v}


def extract_doc_text(path, ext):
    """문서 파일의 텍스트. 표와 서식은 일부 평문으로 바뀔 수 있음"""
    if ext in (".pdf", ".docx", ".pptx", ".xlsx"):
        markitdown = require("markitdown", PIP_MARKITDOWN)
        return markitdown.MarkItDown(enable_plugins=False).convert(str(path)).text_content or ""
    if ext == ".csv":
        return Path(path).read_text(encoding="utf-8", errors="replace")
    if ext == ".hwpx":
        try:
            from hwpx.tools.text_extractor import TextExtractor
        except ImportError as exc:
            raise MissingDependency(PIP_HWPX) from exc
        with TextExtractor(str(path)) as extractor:
            return extractor.extract_text(paragraph_separator="\n\n", skip_empty=True)
    if ext == ".hwp":
        if importlib.util.find_spec("hwp5") is None:
            raise MissingDependency(PIP_HWP)
        # 현재 파이썬으로 실행해야 PATH와 무관하게 같은 환경의 pyhwp를 사용함. 표와 그림은 자리표시로 바뀜
        cmd = [sys.executable, "-c", "import sys; from hwp5.hwp5txt import main; sys.exit(main())", str(path)]
        result = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace",
                                timeout=HWP5TXT_TIMEOUT_SEC)
        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip()[-200:] or f"종료 코드 {result.returncode}")
        return result.stdout
    return ""


def read_document(record, path, ext, max_chars, install):
    """문서 텍스트를 record의 content에 기록. 실패하면 사유를 기록"""
    try:
        text = extract_doc_text(path, ext)
    except MissingDependency as exc:
        mark_failure(record, Reason.MISSING_DEPENDENCY)
        install.add(f"python -m pip install {exc}")
        return
    except Exception as exc:  # noqa: BLE001 추출 엔진별 예외 종류가 달라 한 사유로 기록
        log(f"[WARN] 텍스트 추출 오류 {ext}: {exc}")
        mark_failure(record, Reason.EXTRACT_FAILED)
        return
    if len(text.strip()) < MIN_DOC_TEXT_CHARS:
        mark_failure(record, Reason.TEXT_EMPTY)
        return
    set_content(record, text, max_chars)


def set_content(record, text, max_chars):
    """content_chars는 기록한 본문 길이, source_chars는 잘리기 전 원문 길이"""
    record["content"] = truncate(text, max_chars)
    record["content_chars"] = len(record["content"])
    record["source_chars"] = len(text)


# ---------------------------------------------------------------------------
# 웹 수신: 본문 보강, 문서 내려받기, 이미지 내려받기
# ---------------------------------------------------------------------------
def retrieve(record, policy, out_dir, enrich_chars, enrich, download, install, known, expect_file=False):
    """검색 결과 1건의 본문 보강과 문서 내려받기. 같은 주소는 한 번만 요청.
    known은 이미 저장한 파일의 해시와 경로. expect_file은 확장자 없는 파일 주소(저장소의 내려받기 주소 등)를
    응답 형식으로 판별할 때 사용"""
    url = record.get("url", "")
    url_ext = url_path_ext(url)
    file_like = bool(url_ext) or expect_file
    if not url or not (enrich or (download and file_like)):
        return
    reason = policy.screen(url, record)
    if reason:
        mark_failure(record, reason)
        return
    timeout = DOWNLOAD_TIMEOUT_SEC if file_like else ENRICH_TIMEOUT_SEC
    try:
        resp = policy.get(url, timeout, accept="*/*" if file_like else HTML_ACCEPT)
    except Exception as exc:  # noqa: BLE001
        reason, status = policy.classify_error(exc)
        mark_failure(record, reason, status)
        return
    final_url, content_type = str(resp.url), resp.headers.get("content-type", "")
    ext, extractable = classify_response(final_url, content_type, resp.content)
    if ext:
        record["file_type"] = ext.lstrip(".")
        if download:
            record["saved"], record["sha256"], _ = store_file(
                out_dir, SUBDIR_DOCS, filename_from_url(final_url, ext), resp.content, known)
        if enrich and extractable:
            if download:
                read_document(record, out_dir / record["saved"], ext, enrich_chars, install)
            else:
                with tempfile.TemporaryDirectory() as tmp:
                    tmp_path = Path(tmp) / f"doc{ext}"
                    tmp_path.write_bytes(resp.content)
                    read_document(record, tmp_path, ext, enrich_chars, install)
        return
    if expect_file:
        mark_failure(record, Reason.UNSUPPORTED_CONTENT)
        return
    mime = content_type.lower().split(";")[0].strip()
    if enrich and mime in HTML_TYPES:
        text, _meta = extract_web_page(resp.text, final_url)
        # 자바스크립트로 내용을 표시하는 페이지는 사이트 이름 정도만 추출되므로 본문 없음으로 기록
        if len(text.strip()) < MIN_WEB_TEXT_CHARS:
            mark_failure(record, Reason.TEXT_EMPTY)
            return
        set_content(record, text, enrich_chars)


def download_image(record, policy, out_dir, base_name, known):
    """원본 이미지를 먼저 받고 실패하면 미리보기 이미지를 받음"""
    last = None
    for source_type, url in (("original", record.get("image")), ("thumbnail", record.get("thumbnail"))):
        if not url:
            continue
        probe = {}
        reason = policy.screen(url, probe)
        if probe.get("robots"):
            record["robots"] = probe["robots"]
        if reason:
            last = (reason, None)
            continue
        try:
            resp = policy.get(url, IMAGE_TIMEOUT_SEC, accept="image/*,*/*;q=0.8")
        except Exception as exc:  # noqa: BLE001
            last = policy.classify_error(exc)
            continue
        content_type = resp.headers.get("content-type", "").lower()
        if "image" not in content_type:
            last = (Reason.UNSUPPORTED_CONTENT, None)
            continue
        if len(resp.content) > MAX_IMAGE_BYTES:
            last = (Reason.TOO_LARGE, None)
            continue
        ext = next((e for t, e in IMAGE_EXT_BY_TYPE.items() if t in content_type), None)
        if not ext:
            path_ext = os.path.splitext(urlsplit(url).path)[1].lower()
            ext = path_ext if path_ext in IMAGE_EXT_BY_TYPE.values() else ".jpg"
        saved, digest, _ = store_file(out_dir, SUBDIR_IMAGES, base_name + ext, resp.content, known)
        record.update({"saved": saved, "sha256": digest, "image_source": source_type,
                       "size_bytes": len(resp.content)})
        record.pop("reason", None)
        return
    if last:
        mark_failure(record, *last)


# ---------------------------------------------------------------------------
# 검색: ddgs 엔진 선택과 호출
# ---------------------------------------------------------------------------
_last_search_at = [0.0]


def available_engines(category):
    try:
        from ddgs.engines import ENGINES
    except Exception:  # noqa: BLE001 ddgs 내부 구조가 바뀌면 엔진 목록 확인을 생략
        return None
    return ENGINES.get(category, {})


def backend_order(category, requested, policy):
    """시도할 엔진 순서. 요청 엔진, 1순위 엔진, 그 밖의 엔진 순서이며 제외 목록과 robots.txt 비허용 엔진은 뺌"""
    engines = available_engines(category)
    if engines is None:
        return [requested]
    preferred = [requested] + ([PRIMARY_BACKEND] if requested != PRIMARY_BACKEND else [])
    order = preferred + [n for n in engines if n not in preferred and n not in EXCLUDED_BACKENDS]
    usable = []
    for name in order:
        engine = engines.get(name)
        if engine is None:
            log(f"[INFO] {category} 범주에 {name} 엔진 없음")
            continue
        url = getattr(engine, "search_url", "") or ""
        # 호스트가 정해지지 않은 엔진은 robots.txt를 확인할 수 없으므로 준수 설정에서 제외
        checkable = url and "{" not in urlsplit(url).netloc
        if policy.robots_mode == "follow" and (not checkable or not policy.robots_allows(url)):
            log(f"[INFO] {name} 엔진은 자동 접근 비허용 또는 확인 불가로 제외")
            continue
        usable.append(name)
    return usable


def run_search(category, query, region, safesearch, timelimit, max_results, backends, filters):
    """반환값: (결과 목록, 사용 엔진, 오류 목록). 엔진 순서대로 시도하고 결과가 나오면 종료"""
    ddgs = require("ddgs", PIP_CORE)
    errors = []
    for backend in backends:
        wait = SEARCH_INTERVAL_SEC - (time.monotonic() - _last_search_at[0])
        if wait > 0:
            time.sleep(wait)
        _last_search_at[0] = time.monotonic()
        kwargs = {"query": query, "region": region, "safesearch": safesearch,
                  "max_results": max_results, "backend": backend, **filters}
        if timelimit and timelimit in TIMELIMIT_BY_TYPE.get(category, ""):
            kwargs["timelimit"] = timelimit
        try:
            results = getattr(ddgs.DDGS(timeout=SEARCH_TIMEOUT_SEC), category)(**kwargs)
            if results:
                return results, backend, errors
            errors.append(f"{backend}: 결과 없음")
        except Exception as exc:  # noqa: BLE001 엔진별 예외를 모아 결과 JSON에 기록
            errors.append(f"{backend}: {exc}")
            log(f"[WARN] {category} {backend} {region}: {exc}")
    return [], None, errors


def normalize(item, category):
    """ddgs 결과를 공통 필드로 정리. 유형별 원본 키 이름이 다르기 때문"""
    url_key = {"text": "href", "news": "url", "videos": "content", "images": "url"}[category]
    record = {"title": item.get("title", ""), "url": item.get(url_key, ""),
              "snippet": item.get("body", "") or item.get("description", "") or item.get("info", "")}
    if category == "news":
        record.update({"date": item.get("date", ""), "source": item.get("source", "")})
    elif category == "videos":
        record.update({"duration": item.get("duration", ""), "source": item.get("publisher", ""),
                       "date": item.get("published", ""), "uploader": item.get("uploader", ""),
                       "views": (item.get("statistics") or {}).get("viewCount", "")})
    elif category == "images":
        record.update({"image": item.get("image", ""), "thumbnail": item.get("thumbnail", ""),
                       "width": item.get("width", ""), "height": item.get("height", ""),
                       "source": item.get("source", "")})
    return {k: v for k, v in record.items() if v not in ("", None)}


def dedupe(records):
    seen, kept = set(), []
    for record in records:
        url = record.get("url", "")
        if url and url in seen:
            continue
        seen.add(url)
        kept.append(record)
    return kept


def parse_regions(value):
    regions = [r.strip().lower() for r in value.split(",") if r.strip()]
    invalid = [r for r in regions if not REGION_PATTERN.match(r)]
    if invalid or not regions:
        raise ValueError(f"지역 코드 형식 오류: {', '.join(invalid) or value} (예: kr-kr, us-en, wt-wt)")
    return regions


def collect(category, queries, regions, per_query_max, args, policy, meta):
    """쿼리와 지역 조합으로 검색하고 결과를 합침. 여러 지역이면 지역당 결과 수를 나눔"""
    backends = backend_order(category, args.backend, policy)
    meta["errors"] = []
    if not backends:
        meta["errors"].append("사용 가능한 검색 엔진 없음")
        return []
    filters = {k: v for k, v in getattr(args, "filters", {}).items() if v}
    per_region = per_query_max
    if len(regions) > 1 and not getattr(args, "docs", False):
        per_region = max(per_query_max // len(regions), MIN_RESULTS_PER_REGION)
    collected = []
    for query in queries:
        for region in regions:
            results, used, errors = run_search(category, query, region, args.safesearch,
                                               args.timelimit, per_region, backends, filters)
            meta["errors"].extend(errors)
            if used:
                meta.setdefault("backends_used", [])
                if used not in meta["backends_used"]:
                    meta["backends_used"].append(used)
            collected.extend(normalize(item, category) for item in results)
    return collected


# ---------------------------------------------------------------------------
# 수집 목록 (index.json, index.md)
# ---------------------------------------------------------------------------
def load_index(out_dir):
    path = out_dir / INDEX_JSON
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"created": now_iso(), "records": []}


def render_index(index):
    record_count = LABELS["records_fmt"].format(n=len(index["records"]))
    lines = [f"# {LABELS['title']}", "", f"> {LABELS['updated']} {index.get('updated', '')} · {record_count}", ""]
    fields = LABELS["fields"]
    for entry in index["records"]:
        kind = entry["kind"]
        heading = entry.get("query") or entry.get("url", "")
        lines += ["---", "", f"## {entry['no']}. {heading}", ""]
        parts = [LABELS["type"].get(kind, kind)]
        if entry.get("regions"):
            parts.append(f"{LABELS['region']} {', '.join(entry['regions'])}")
        if kind in ("text", "news", "docs", "images", "videos"):
            period = LABELS["period_codes"].get(entry.get("timelimit"), LABELS["all_period"])
            parts.append(f"{LABELS['period']} {period}")
            parts.append(f"{LABELS['safesearch']} {entry.get('safesearch', '')}")
        parts.append(LABELS["access"].get(entry.get("access", {}).get("robots", "follow"), ""))
        parts.append(entry.get("time", ""))
        parts.append(LABELS["results_fmt"].format(n=len(entry.get("results", []))))
        lines += ["> " + " · ".join(p for p in parts if p), ""]
        if not entry.get("results") and entry.get("errors"):
            lines += [f"> {LABELS['no_results']}", ""]
        for i, item in enumerate(entry.get("results", []), 1):
            lines += [f"### {entry['no']}-{i}. {item.get('title') or item.get('url', '')}", "",
                      LABELS["table_header"], "|---|---|"]
            rows = [("url", item.get("url")), ("source", item.get("source")), ("date", item.get("date")),
                    ("authors", item.get("authors")), ("doi", item.get("doi")),
                    ("file_type", item.get("file_type")), ("saved", item.get("saved")),
                    ("size", f"{item['width']}x{item['height']}" if item.get("width") and item.get("height") else None),
                    ("image", item.get("image")), ("duration", item.get("duration")),
                    ("views", item.get("views")), ("cited_by", item.get("cited_by")),
                    ("oa_url", item.get("oa_url")),
                    ("robots", LABELS["robots_disallowed_note"] if item.get("robots") == "disallowed" else None),
                    ("reason", LABELS["reasons"].get(Reason(item["reason"])) if item.get("reason") else None)]
            for key, value in rows:
                if value not in (None, "", []):
                    cell = str(value).replace("|", "\\|").replace("\n", " ")
                    lines.append(f"| {fields[key]} | {cell} |")
            lines.append("")
            if item.get("snippet"):
                lines += [f"> {item['snippet']}", ""]
            if item.get("content"):
                preview = truncate(item["content"], INDEX_PREVIEW_CHARS)
                lines += [f"#### {LABELS['body']}", ""]
                lines += [f"> {line}" if line.strip() else ">" for line in preview.split("\n")]
                lines.append("")
    return "\n".join(lines) + "\n"


def save_index(out_dir, index):
    out_dir.mkdir(parents=True, exist_ok=True)
    index["updated"] = now_iso()
    (out_dir / INDEX_JSON).write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    md_path = out_dir / INDEX_MD
    md_path.write_text(render_index(index), encoding="utf-8")
    return md_path


def add_record(out_dir, entry):
    index = load_index(out_dir)
    entry["no"] = len(index["records"]) + 1
    index["records"].append(entry)
    return save_index(out_dir, index)


def summarize(entry, out_dir, md_path, install):
    """결과 JSON. 수집 목록 경로, 저장 파일, 미수집 주소와 사유를 함께 반환"""
    results = entry.get("results", [])
    return {**entry, "total": len(results),
            "saved_files": [str(out_dir / r["saved"]) for r in results if r.get("saved")],
            "not_collected": [{"url": r.get("url"), "reason": r["reason"]} for r in results if r.get("reason")],
            "install": sorted(install), "index_md": str(md_path)}


# ---------------------------------------------------------------------------
# 하위 명령
# ---------------------------------------------------------------------------
def make_policy(args):
    return AccessPolicy(args.user_agent, args.robots, args.interval, args.lang)


def base_entry(kind, args, policy, regions=None):
    entry = {"kind": kind, "query": getattr(args, "query", None), "time": now_iso(),
             "access": policy.describe()}
    if regions:
        entry.update({"regions": regions, "safesearch": args.safesearch,
                      "timelimit": getattr(args, "timelimit", None)})
    return entry


def cmd_search(args, out_dir):
    policy = make_policy(args)
    regions = parse_regions(args.region)
    category = args.type
    max_results = args.max_results or DEFAULTS_MAX[category]
    if args.docs:
        formats = [f.strip() for f in args.doc_formats.split(",") if f.strip() in DOC_QUERY_TEMPLATES]
        queries = [DOC_QUERY_TEMPLATES[f].format(q=args.query) for f in formats] or [args.query]
        per_query = max(max_results // len(queries), MIN_RESULTS_PER_DOC_QUERY)
    else:
        queries, per_query = [args.query], max_results
    entry = base_entry("docs" if args.docs else category, args, policy, regions)
    results = collect(category, queries, regions, per_query, args, policy, entry)
    if args.docs:
        results = [r for r in results if url_path_ext(r.get("url", ""))]
    results = dedupe(results)[:max_results]
    install, known = set(), build_known_files(out_dir)
    enrich = not args.no_enrich and category in ("text", "news")
    for i, record in enumerate(results, 1):
        log(f"[RETRIEVE] ({i}/{len(results)}) {record.get('url', '')[:80]}")
        retrieve(record, policy, out_dir, args.enrich_chars, enrich, not args.no_download, install, known)
    entry["results"] = results
    md_path = add_record(out_dir, entry)
    return summarize(entry, out_dir, md_path, install)


def cmd_images(args, out_dir):
    policy = make_policy(args)
    regions = parse_regions(args.region)
    max_results = args.max_results or DEFAULTS_MAX["images"]
    args.filters = {"size": args.size, "color": args.color, "type_image": args.type_image,
                    "layout": args.layout, "license_image": args.license_image}
    entry = base_entry("images", args, policy, regions)
    results = dedupe(collect("images", [args.query], regions, max_results, args, policy, entry))[:max_results]
    if not args.no_download:
        known = build_known_files(out_dir)
        for i, record in enumerate(results, 1):
            title = safe_slug(record.get("title", ""), 30)
            source = safe_slug(record.get("source", ""), 20)
            name = "_".join(p for p in (title or safe_slug(args.query, 40), source) if p) + f"_{i:02d}"
            log(f"[IMAGE] ({i}/{len(results)}) {record.get('image', '')[:70]}")
            download_image(record, policy, out_dir, name, known)
    entry["results"] = results
    if args.license_image:
        entry["license_filter"] = args.license_image
    md_path = add_record(out_dir, entry)
    return summarize(entry, out_dir, md_path, set())


def cmd_videos(args, out_dir):
    policy = make_policy(args)
    regions = parse_regions(args.region)
    max_results = args.max_results or DEFAULTS_MAX["videos"]
    args.filters = {"resolution": args.resolution, "duration": args.duration,
                    "license_videos": args.license_videos}
    entry = base_entry("videos", args, policy, regions)
    entry["results"] = dedupe(collect("videos", [args.query], regions, max_results, args, policy, entry))[:max_results]
    md_path = add_record(out_dir, entry)
    return summarize(entry, out_dir, md_path, set())


def normalize_work(work, max_authors=3):
    names = [(a.get("author") or {}).get("display_name") for a in work.get("authorships") or []]
    names = [n for n in names if n]
    authors = ", ".join(names[:max_authors]) + (" 외" if len(names) > max_authors else "")
    location = work.get("primary_location") or {}
    best = work.get("best_oa_location") or {}
    record = {"title": work.get("display_name") or work.get("title") or "",
              "url": work.get("doi") or location.get("landing_page_url") or work.get("id", ""),
              "doi": work.get("doi"), "date": work.get("publication_date"), "authors": authors,
              "source": (location.get("source") or {}).get("display_name"),
              "work_type": work.get("type"), "cited_by": work.get("cited_by_count"),
              "oa_url": (work.get("open_access") or {}).get("oa_url"), "pdf_url": best.get("pdf_url"),
              "openalex_id": work.get("id")}
    return {k: v for k, v in record.items() if v not in ("", None)}


def cmd_scholar(args, out_dir):
    policy = make_policy(args)
    max_results = args.max_results or DEFAULTS_MAX["scholar"]
    filters = []
    if args.from_year:
        filters.append(f"from_publication_date:{args.from_year}-01-01")
    if args.to_year:
        filters.append(f"to_publication_date:{args.to_year}-12-31")
    if args.oa_only:
        filters.append("is_oa:true")
    params = {"search": args.query, "per_page": max_results}
    if filters:
        params["filter"] = ",".join(filters)
    if os.environ.get(OPENALEX_KEY_ENV):
        params["api_key"] = os.environ[OPENALEX_KEY_ENV]
    entry = base_entry("scholar", args, policy)
    entry["filters"] = params.get("filter")
    reason = policy.screen(OPENALEX_WORKS_URL, {})
    if reason:
        entry.update({"results": [], "errors": [LABELS["reasons"][reason]]})
        return summarize(entry, out_dir, add_record(out_dir, entry), set())
    try:
        data = policy.get(OPENALEX_WORKS_URL, FETCH_TIMEOUT_SEC, params=params).json()
    except Exception as exc:  # noqa: BLE001
        entry.update({"results": [], "errors": [str(exc)]})
        return summarize(entry, out_dir, add_record(out_dir, entry), set())
    results = [normalize_work(w) for w in data.get("results", [])]
    install, known = set(), build_known_files(out_dir)
    if args.download_oa:
        for record in results:
            # PDF 주소가 없으면 공개 원문 주소를 받아 문서 파일인지 응답 형식으로 확인
            target = record.get("pdf_url") or record.get("oa_url")
            if not target:
                continue
            doc = {"url": target}
            retrieve(doc, policy, out_dir, 0, False, True, install, known, expect_file=True)
            for key in ("saved", "sha256", "file_type", "reason", "status_code", "robots"):
                if key in doc:
                    record[key] = doc[key]
    entry["results"] = results
    entry["total_available"] = (data.get("meta") or {}).get("count")
    md_path = add_record(out_dir, entry)
    return summarize(entry, out_dir, md_path, install)


def store_fetched_document(record, resp, final_url, ext, extractable, args, out_dir, install, known):
    """지정 주소의 문서 파일을 docs 폴더에 보관하고 텍스트를 추출. --no-download이면 임시 파일에서 추출만 수행.
    같은 내용의 파일이 이미 있으면 기존 파일을 가리키고 duplicate를 기록하며 이름 변경은 rename으로 수행"""
    record["file_type"] = ext.lstrip(".")
    name = sanitize_filename(args.rename) if args.rename else filename_from_url(final_url, ext)
    if not args.no_download:
        saved, digest, duplicate = store_file(out_dir, SUBDIR_DOCS, name, resp.content, known)
        record.update({"title": Path(saved).name, "saved": saved, "sha256": digest})
        if duplicate:
            record["duplicate"] = True
        if extractable:
            read_document(record, out_dir / saved, ext, args.max_chars, install)
        return
    record["title"] = name
    if not extractable:
        mark_failure(record, Reason.UNSUPPORTED_CONTENT)
        return
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / f"doc{ext}"
        path.write_bytes(resp.content)
        read_document(record, path, ext, args.max_chars, install)


def store_fetched_page(record, resp, final_url, args, out_dir):
    """웹 본문을 YAML 머리말이 붙은 마크다운 파일로 pages 폴더에 저장. 본문이 없는 페이지는 파일 없이 사유만 기록"""
    text, meta = extract_web_page(resp.text, final_url)
    record.update({"title": meta.get("title", ""), "source": meta.get("site"),
                   "date": meta.get("date"), "authors": meta.get("author")})
    if len(text.strip()) < MIN_WEB_TEXT_CHARS:
        mark_failure(record, Reason.TEXT_EMPTY)
        return
    stem = safe_slug(meta.get("title", ""), 60) or "page"
    page_path = unique_path(out_dir / SUBDIR_PAGES, f"{stem}.md")
    header = {"source": final_url, **meta, "fetched_at": now_iso(), "char_count": len(text)}
    front = "\n".join(f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in header.items())
    page_path.write_text(f"---\n{front}\n---\n\n{text}\n", encoding="utf-8")
    record["saved"] = relative_to_out(out_dir, page_path)
    set_content(record, text, args.max_chars)


def cmd_fetch(args, out_dir):
    policy = make_policy(args)
    entry = base_entry("fetch", args, policy)
    entry["url"] = args.url
    record = {"url": args.url}
    entry["results"] = [record]
    install = set()
    reason = policy.screen(args.url, record)
    if reason:
        mark_failure(record, reason)
        return summarize(entry, out_dir, add_record(out_dir, entry), install)
    url_ext = url_path_ext(args.url)
    try:
        resp = policy.get(args.url, args.timeout, accept="*/*" if url_ext else HTML_ACCEPT)
    except Exception as exc:  # noqa: BLE001
        mark_failure(record, *policy.classify_error(exc))
        return summarize(entry, out_dir, add_record(out_dir, entry), install)
    final_url, content_type = str(resp.url), resp.headers.get("content-type", "")
    record["url"] = final_url
    ext, extractable = classify_response(final_url, content_type, resp.content)
    mime = content_type.lower().split(";")[0].strip()
    if ext:
        store_fetched_document(record, resp, final_url, ext, extractable, args, out_dir, install,
                               build_known_files(out_dir))
    elif mime in HTML_TYPES:
        store_fetched_page(record, resp, final_url, args, out_dir)
    else:
        mark_failure(record, Reason.UNSUPPORTED_CONTENT)
        record["content_type"] = content_type
    record = {k: v for k, v in record.items() if v not in ("", None)}
    entry["results"] = [record]
    md_path = add_record(out_dir, entry)
    return summarize(entry, out_dir, md_path, install)


def cmd_rename(args, out_dir):
    """파일 이름을 바꾸고 수집 목록의 저장 파일 값을 함께 고침. URL 등 다른 값은 유지"""
    source = Path(args.file)
    source = source if source.is_absolute() else out_dir / source
    if not source.is_file():
        raise FileNotFoundError(f"파일 없음: {source}")
    new_name = sanitize_filename(args.to)
    if not Path(new_name).suffix:
        new_name += source.suffix
    target = unique_path(source.parent, new_name)
    old_rel = relative_to_out(out_dir, source)
    source.rename(target)
    new_rel = relative_to_out(out_dir, target)
    index = load_index(out_dir)
    updated = 0
    for entry in index["records"]:
        for record in entry.get("results", []):
            if record.get("saved") == old_rel:
                record["saved"] = new_rel
                updated += 1
    md_path = save_index(out_dir, index)
    # 운영체제가 허용하지 않는 문자나 길이 제한으로 이름이 바뀌면 그 사실을 함께 반환
    return {"renamed": True, "from": old_rel, "to": new_rel, "name_adjusted": Path(new_rel).name != args.to,
            "index_records_updated": updated, "index_md": str(md_path)}


def cmd_bundle(args, out_dir):
    files = [p for sub in (SUBDIR_DOCS, SUBDIR_IMAGES, SUBDIR_PAGES) if (out_dir / sub).exists()
             for p in sorted((out_dir / sub).rglob("*")) if p.is_file()]
    files += [out_dir / name for name in (INDEX_MD, INDEX_JSON) if (out_dir / name).exists()]
    if not files:
        return {"bundled": False, "reason": "수집 파일 없음", "file_count": 0}
    # 같은 이름의 묶음 파일은 이 명령이 만든 파생 파일이므로 최신 수집 상태로 덮어씀
    zip_path = out_dir / f"{sanitize_filename(args.name)}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in files:
            zf.write(path, relative_to_out(out_dir, path))
    return {"bundled": True, "zip_path": str(zip_path), "file_count": len(files),
            "zip_bytes": zip_path.stat().st_size}


# ---------------------------------------------------------------------------
# 명령행
# ---------------------------------------------------------------------------
def build_parser():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--out-dir", help=f"작업 폴더 (기본: 환경변수 {OUT_DIR_ENV} 또는 ./{DEFAULT_OUT_DIR})")
    common.add_argument("--user-agent", help="요청 식별 문자열 (기본: 스킬 이름과 버전, 연락처 환경변수)")
    common.add_argument("--robots", choices=["follow", "record"], default="follow",
                        help="robots.txt 적용 방식. follow는 비허용 주소 제외, record는 확인 결과만 기록")
    common.add_argument("--interval", type=float, default=DEFAULT_HOST_INTERVAL_SEC,
                        help="같은 호스트 요청 사이의 최소 간격(초)")
    common.add_argument("--lang", help="Accept-Language 값 (예: ko,en;q=0.8)")

    search_opts = argparse.ArgumentParser(add_help=False)
    search_opts.add_argument("--query", "-q", required=True)
    search_opts.add_argument("--region", "-r", default="wt-wt", help="쉼표로 구분한 지역 코드 (예: kr-kr,wt-wt)")
    search_opts.add_argument("--max-results", "-m", type=int, default=0, help="최대 결과 수 (0은 유형별 기본값)")
    search_opts.add_argument("--backend", "-b", default=PRIMARY_BACKEND)
    search_opts.add_argument("--safesearch", "-ss", choices=["on", "moderate", "off"], default="moderate")
    search_opts.add_argument("--timelimit", "-tl", choices=list("dwmy"), default=None)

    ap = argparse.ArgumentParser(description="기획 및 리서치용 자료 수집")
    sub = ap.add_subparsers(dest="command", required=True)

    p = sub.add_parser("search", parents=[common, search_opts], help="웹, 뉴스, 문서 파일 검색")
    p.add_argument("--type", "-t", choices=["text", "news"], default="text")
    p.add_argument("--docs", action="store_true", help="문서 파일 주소만 검색")
    p.add_argument("--doc-formats", default=DEFAULT_DOC_FORMATS,
                   help=f"문서 검색 형식 ({', '.join(DOC_QUERY_TEMPLATES)})")
    p.add_argument("--enrich-chars", "-ec", type=int, default=ENRICH_CHARS, help="결과당 본문 글자 수 (0은 제한 없음)")
    p.add_argument("--no-enrich", action="store_true", help="본문 보강 없이 요약문만 기록")
    p.add_argument("--no-download", action="store_true", help="문서 자동 내려받기 끔")

    p = sub.add_parser("images", parents=[common, search_opts], help="이미지 검색 및 내려받기")
    for opt in ("--size", "--color", "--type-image", "--layout", "--license-image"):
        p.add_argument(opt, default=None)
    p.add_argument("--no-download", action="store_true")

    p = sub.add_parser("videos", parents=[common, search_opts], help="동영상 검색")
    for opt in ("--resolution", "--duration", "--license-videos"):
        p.add_argument(opt, default=None)

    p = sub.add_parser("scholar", parents=[common], help="OpenAlex 학술 문헌 검색")
    p.add_argument("--query", "-q", required=True)
    p.add_argument("--max-results", "-m", type=int, default=0)
    p.add_argument("--from-year", type=int)
    p.add_argument("--to-year", type=int)
    p.add_argument("--oa-only", action="store_true", help="공개 원문이 있는 문헌만")
    p.add_argument("--download-oa", action="store_true", help="공개 PDF 내려받기")

    p = sub.add_parser("fetch", parents=[common], help="지정 주소의 본문 추출 또는 파일 내려받기")
    p.add_argument("--url", "-u", required=True)
    p.add_argument("--max-chars", "-mc", type=int, default=0, help="결과 JSON 본문 글자 수 (0은 제한 없음)")
    p.add_argument("--timeout", "-to", type=int, default=FETCH_TIMEOUT_SEC)
    p.add_argument("--no-download", action="store_true", help="문서 파일 보관 없이 텍스트만 추출")
    p.add_argument("--rename", help="내려받는 문서 파일의 이름 (확장자 포함)")

    p = sub.add_parser("rename", parents=[common], help="내려받은 파일 이름 변경")
    p.add_argument("--file", required=True, help="작업 폴더 기준 상대 경로 또는 절대 경로")
    p.add_argument("--to", required=True, help="새 파일 이름")

    p = sub.add_parser("bundle", parents=[common], help="수집 파일을 zip 1개로 묶기")
    p.add_argument("--name", default="paper-trail", help="zip 파일 이름 (확장자 제외)")
    return ap


COMMANDS = {"search": cmd_search, "images": cmd_images, "videos": cmd_videos, "scholar": cmd_scholar,
            "fetch": cmd_fetch, "rename": cmd_rename, "bundle": cmd_bundle}


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = build_parser()
    args = ap.parse_args()
    out_dir = resolve_out_dir(args.out_dir)
    try:
        output = COMMANDS[args.command](args, out_dir)
    except MissingDependency as exc:
        print(json.dumps({"error": "missing_dependency", "install": f"python -m pip install {exc}"},
                         ensure_ascii=False, indent=2))
        sys.exit(2)
    except ValueError as exc:
        ap.error(str(exc))
    except Exception as exc:  # noqa: BLE001 예기치 않은 오류는 원인과 함께 종료
        import traceback
        traceback.print_exc(file=sys.stderr)
        print(json.dumps({"error": "failed", "detail": str(exc)}, ensure_ascii=False, indent=2))
        sys.exit(1)
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
