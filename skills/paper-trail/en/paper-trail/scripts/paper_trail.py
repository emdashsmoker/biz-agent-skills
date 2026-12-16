#!/usr/bin/env python3
"""Source collection script for planning and research (paper-trail)

Intended use
    Literature collection for education and research. Not for continuous scraping services, resale of search
    results, bulk marketing, bulk data collection for model development, or similar work.

Subcommands
    search   web and news search, document file search, result text enrichment, automatic document download
    images   image search and download
    videos   video search (records search result metadata only)
    scholar  OpenAlex scholarly search, open-access PDF download
    fetch    main text extraction or file download for a given URL
    rename   rename a downloaded file and update the collection list
    bundle   bundle collected files into one zip file

Output
    stdout          result JSON
    stderr          progress and warnings
    working folder  docs/, images/, pages/, index.json, index.md

Examples
    python paper_trail.py search -q "semiconductor industry outlook" --region kr-kr,wt-wt
    python paper_trail.py search -q "semiconductor industry outlook report" --docs --doc-formats pdf,office,hwp
    python paper_trail.py search -q "semiconductor exports" -t news -tl w
    python paper_trail.py images -q "smart city concept diagram" --license-image Share
    python paper_trail.py scholar -q "semiconductor industrial policy" --from-year 2020 --download-oa
    python paper_trail.py fetch -u "https://example.org/report.pdf" --rename "Publisher(2025)_Report_Title.pdf"
    python paper_trail.py rename --file docs/report.pdf --to "Publisher(2025)_Report_Title.pdf"
    python paper_trail.py bundle --name semiconductor_source_collection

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
# Settings
# ---------------------------------------------------------------------------
VERSION = "1.0.0"
PRODUCT_TOKEN = "paper-trail"  # name used in the request identifier and for robots.txt matching
OUT_DIR_ENV = "PAPER_TRAIL_DIR"
DEFAULT_OUT_DIR = "paper-trail"
CONTACT_ENV = "PAPER_TRAIL_CONTACT"  # contact appended to the identifier (email, web address, etc.)
OPENALEX_KEY_ENV = "OPENALEX_API_KEY"
OPENALEX_WORKS_URL = "https://api.openalex.org/works"
SUBDIR_DOCS, SUBDIR_IMAGES, SUBDIR_PAGES = "docs", "images", "pages"
INDEX_JSON, INDEX_MD = "index.json", "index.md"

PRIMARY_BACKEND = "duckduckgo"
# ddgs engine names left out of the fallback candidates when the first engine fails. The list follows the automated
# collection policy and source quality criteria at release time; adjust it to the policy of your environment.
# A name absent from the engine list at run time has no effect
EXCLUDED_BACKENDS = frozenset({"yahoo", "mojeek", "wikipedia", "grokipedia", "annasarchive"})

SEARCH_INTERVAL_SEC = 2.0  # minimum gap between search calls, to limit load on search services
DEFAULT_HOST_INTERVAL_SEC = 1.0  # minimum gap between requests to the same host
SEARCH_TIMEOUT_SEC = 10
ROBOTS_TIMEOUT_SEC = 10
ENRICH_TIMEOUT_SEC = 8
FETCH_TIMEOUT_SEC = 15
DOWNLOAD_TIMEOUT_SEC = 30
IMAGE_TIMEOUT_SEC = 10
HWP5TXT_TIMEOUT_SEC = 60

ENRICH_CHARS = 1500  # default characters of main text added per result
INDEX_PREVIEW_CHARS = 3000  # upper limit of the text preview in the collection list
MIN_WEB_TEXT_CHARS = 50  # extraction shorter than this counts as a failure and the simple extractor is used
MIN_DOC_TEXT_CHARS = 10  # document text shorter than this is treated as a scanned file or similar
MAX_IMAGE_BYTES = 10 * 1024 * 1024
MAX_FILENAME_CHARS = 150
MIN_RESULTS_PER_REGION = 5  # minimum results per region when several regions are searched
MIN_RESULTS_PER_DOC_QUERY = 3  # minimum results per query in document search
TRUNCATION_MARK = "\n\n[... truncated ...]"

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
PDF_SIGNATURE = b"%PDF"  # first bytes of a PDF file; without them a .pdf URL is treated as a notice page or similar
# (extension, text extraction supported)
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
    """Reason an item was not collected. The same value is written to the collection list and the result JSON"""
    ROBOTS_DISALLOWED = "robots_disallowed"
    HTTP_ERROR = "http_error"
    NETWORK_ERROR = "network_error"
    UNSUPPORTED_CONTENT = "unsupported_content"
    TOO_LARGE = "too_large"
    TEXT_EMPTY = "text_empty"
    EXTRACT_FAILED = "extract_failed"
    MISSING_DEPENDENCY = "missing_dependency"


LABELS = {
    "title": "Collection list",
    "table_header": "| Field | Value |",
    "updated": "Updated",
    "records_fmt": "entries: {n}",
    "results_fmt": "results: {n}",
    "all_period": "all",
    "period_codes": {"d": "past day", "w": "past week", "m": "past month", "y": "past year"},
    "no_results": "No search results received",
    "type": {"text": "Web", "news": "News", "docs": "Documents", "images": "Images", "videos": "Videos",
             "scholar": "Scholarly literature", "fetch": "Given URL"},
    "region": "Region",
    "period": "Period",
    "safesearch": "SafeSearch",
    "access": {"follow": "robots.txt followed", "record": "robots.txt result recorded"},
    "fields": {"url": "URL", "source": "Source", "date": "Date", "authors": "Authors", "doi": "DOI",
               "file_type": "File type", "saved": "Saved file", "size": "Size", "image": "Image URL",
               "duration": "Duration", "views": "Views", "cited_by": "Cited by", "oa_url": "Open access",
               "robots": "robots.txt", "reason": "Reason not collected"},
    "robots_disallowed_note": "marked as disallowed for automated collection",
    "body": "Main text",
    "reasons": {
        Reason.ROBOTS_DISALLOWED: "site disallows automated collection (robots.txt)",
        Reason.HTTP_ERROR: "HTTP error",
        Reason.NETWORK_ERROR: "connection failed or timed out",
        Reason.UNSUPPORTED_CONTENT: "unsupported format",
        Reason.TOO_LARGE: "exceeds size limit",
        Reason.TEXT_EMPTY: "no extracted text (scanned file, page that displays its content with JavaScript, etc.)",
        Reason.EXTRACT_FAILED: "text extraction error",
        Reason.MISSING_DEPENDENCY: "extraction package not installed",
    },
}


# ---------------------------------------------------------------------------
# Common utilities
# ---------------------------------------------------------------------------
class MissingDependency(Exception):
    """Package not installed. Reports the install command and leaves the environment unchanged"""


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
    """Replace characters the operating system does not allow with underscores and limit the length. The extension is kept"""
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).strip().rstrip(". ")
    stem, suffix = os.path.splitext(name)
    # trailing spaces and dots left after cutting cause file name errors on some operating systems, so remove them
    stem = stem[:MAX_FILENAME_CHARS - len(suffix)].rstrip(" ._")
    return (stem + suffix) or "file"


def safe_slug(text, max_len):
    text = re.sub(r"[^\w\s가-힣]", "", text or "")
    text = re.sub(r"\s+", "_", text.strip())
    return text[:max_len]


def unique_path(directory, filename):
    """Return a path with a number appended so an existing file is not overwritten"""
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
    """Returns (extension, text extraction supported). Returns (None, False) for non-documents"""
    mime = content_type.lower().split(";")[0].strip()
    if mime in MIME_MAP:
        return MIME_MAP[mime]
    ext = url_path_ext(url)
    if ext:
        return ext, ext in EXTRACTABLE
    return None, False


def classify_response(url, content_type, content):
    """Classify the document type of a response. HTML responses and .pdf responses without the PDF signature are notice pages or similar and are not documents"""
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
    """Hashes and paths of saved files in the collection list, so that identical content is not saved again"""
    known = {}
    for entry in load_index(out_dir)["records"]:
        for record in entry.get("results", []):
            if record.get("sha256") and record.get("saved") and (out_dir / record["saved"]).is_file():
                known[record["sha256"]] = record["saved"]
    return known


def store_file(out_dir, subdir, filename, content, known):
    """Return the path of an existing file with identical content, or save a new one. Returns (relative path, hash, existing file)"""
    digest = hashlib.sha256(content).hexdigest()
    if digest in known:
        log(f"[SKIP] identical file exists: {known[digest]}")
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
# Access settings: identifier, robots.txt mode, per-host request interval
# ---------------------------------------------------------------------------
def default_user_agent(httpx_version):
    contact = os.environ.get(CONTACT_ENV, "").strip()
    middle = f" (+{contact})" if contact else ""
    return f"{PRODUCT_TOKEN}/{VERSION}{middle} httpx/{httpx_version}"


class AccessPolicy:
    """Access settings applied to every web request. Defaults: skill identifier, robots.txt followed, per-host interval"""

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
        """Per RFC 9309: 4xx means no restrictions; server errors and connection failures mean full disallow"""
        parser = RobotFileParser()
        try:
            self._wait_turn(root)
            resp = self.client.get(root + "/robots.txt", timeout=ROBOTS_TIMEOUT_SEC)
            status, text = resp.status_code, resp.text
        except Exception as exc:  # noqa: BLE001 all connection errors follow the same rule
            log(f"[INFO] robots.txt check failed {root}: {exc}")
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
        """Check before a request. Returns a Reason when the request must not proceed and records the robots.txt result in record"""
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
# Main text and document text extraction
# ---------------------------------------------------------------------------
class HtmlTextExtractor(HTMLParser):
    """Simple extractor used when trafilatura finds no main text"""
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
    """Returns (main text as Markdown, metadata). Metadata keys: title, author, date, site"""
    trafilatura = require("trafilatura", "trafilatura")
    fallback = HtmlTextExtractor()
    try:
        fallback.feed(page_html)
    except Exception:  # noqa: BLE001 read broken HTML as far as possible
        pass
    text = None
    try:
        text = trafilatura.extract(page_html, include_comments=False, include_tables=True,
                                   output_format="markdown")
    except Exception as exc:  # noqa: BLE001
        log(f"[INFO] main text extraction failed, using simple extraction: {exc}")
    if not text or len(text.strip()) <= MIN_WEB_TEXT_CHARS:
        text = fallback.text()
    meta = {"title": fallback.title or None}
    try:
        found = trafilatura.extract_metadata(page_html, default_url=url)
        if found:
            meta.update({"title": found.title or meta["title"], "author": found.author,
                         "date": found.date, "site": found.sitename})
    except Exception:  # noqa: BLE001 metadata is supplementary, so continue on failure
        pass
    return text or "", {k: v for k, v in meta.items() if v}


def extract_doc_text(path, ext):
    """Text of a document file. Tables and formatting may become plain text"""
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
        # Running with the current Python uses this environment's pyhwp regardless of PATH. Tables and pictures become placeholders
        cmd = [sys.executable, "-c", "import sys; from hwp5.hwp5txt import main; sys.exit(main())", str(path)]
        result = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace",
                                timeout=HWP5TXT_TIMEOUT_SEC)
        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip()[-200:] or f"exit code {result.returncode}")
        return result.stdout
    return ""


def read_document(record, path, ext, max_chars, install):
    """Write document text to the record content. On failure, record the reason"""
    try:
        text = extract_doc_text(path, ext)
    except MissingDependency as exc:
        mark_failure(record, Reason.MISSING_DEPENDENCY)
        install.add(f"python -m pip install {exc}")
        return
    except Exception as exc:  # noqa: BLE001 extraction engines raise different exception types, so record one reason
        log(f"[WARN] text extraction error {ext}: {exc}")
        mark_failure(record, Reason.EXTRACT_FAILED)
        return
    if len(text.strip()) < MIN_DOC_TEXT_CHARS:
        mark_failure(record, Reason.TEXT_EMPTY)
        return
    set_content(record, text, max_chars)


def set_content(record, text, max_chars):
    """content_chars is the length of the recorded text, source_chars the length before truncation"""
    record["content"] = truncate(text, max_chars)
    record["content_chars"] = len(record["content"])
    record["source_chars"] = len(text)


# ---------------------------------------------------------------------------
# Web retrieval: text enrichment, document download, image download
# ---------------------------------------------------------------------------
def retrieve(record, policy, out_dir, enrich_chars, enrich, download, install, known, expect_file=False):
    """Text enrichment and document download for one search result. Each URL is requested once.
    known holds hashes and paths of files already saved. expect_file detects files at URLs without an extension
    (repository download URLs, etc.) from the response type"""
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
        # Pages that display their content with JavaScript yield little more than the site name, so record no text
        if len(text.strip()) < MIN_WEB_TEXT_CHARS:
            mark_failure(record, Reason.TEXT_EMPTY)
            return
        set_content(record, text, enrich_chars)


def download_image(record, policy, out_dir, base_name, known):
    """Download the original image first and the thumbnail if that fails"""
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
# Search: ddgs engine selection and calls
# ---------------------------------------------------------------------------
_last_search_at = [0.0]


def available_engines(category):
    try:
        from ddgs.engines import ENGINES
    except Exception:  # noqa: BLE001 skip the engine list check if ddgs internals change
        return None
    return ENGINES.get(category, {})


def backend_order(category, requested, policy):
    """Order of engines to try: the requested engine, the primary engine, then other engines, leaving out excluded and robots.txt-disallowed engines"""
    engines = available_engines(category)
    if engines is None:
        return [requested]
    preferred = [requested] + ([PRIMARY_BACKEND] if requested != PRIMARY_BACKEND else [])
    order = preferred + [n for n in engines if n not in preferred and n not in EXCLUDED_BACKENDS]
    usable = []
    for name in order:
        engine = engines.get(name)
        if engine is None:
            log(f"[INFO] {category} category has no {name} engine")
            continue
        url = getattr(engine, "search_url", "") or ""
        # Engines without a fixed host cannot be checked against robots.txt, so they are left out when robots.txt is followed
        checkable = url and "{" not in urlsplit(url).netloc
        if policy.robots_mode == "follow" and (not checkable or not policy.robots_allows(url)):
            log(f"[INFO] {name} engine left out: automated access disallowed or not checkable")
            continue
        usable.append(name)
    return usable


def run_search(category, query, region, safesearch, timelimit, max_results, backends, filters):
    """Returns (results, engine used, errors). Tries engines in order and stops at the first with results"""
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
            errors.append(f"{backend}: no results")
        except Exception as exc:  # noqa: BLE001 collect per-engine errors into the result JSON
            errors.append(f"{backend}: {exc}")
            log(f"[WARN] {category} {backend} {region}: {exc}")
    return [], None, errors


def normalize(item, category):
    """Normalize ddgs results to common fields, since key names differ by type"""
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
        raise ValueError(f"invalid region code: {', '.join(invalid) or value} (e.g. kr-kr, us-en, wt-wt)")
    return regions


def collect(category, queries, regions, per_query_max, args, policy, meta):
    """Search each query and region combination and merge the results. With several regions, results per region are divided"""
    backends = backend_order(category, args.backend, policy)
    meta["errors"] = []
    if not backends:
        meta["errors"].append("no usable search engine")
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
# Collection list (index.json, index.md)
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
    """Result JSON with the collection list path, saved files, and URLs not collected with reasons"""
    results = entry.get("results", [])
    return {**entry, "total": len(results),
            "saved_files": [str(out_dir / r["saved"]) for r in results if r.get("saved")],
            "not_collected": [{"url": r.get("url"), "reason": r["reason"]} for r in results if r.get("reason")],
            "install": sorted(install), "index_md": str(md_path)}


# ---------------------------------------------------------------------------
# Subcommands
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
    authors = ", ".join(names[:max_authors]) + (" et al." if len(names) > max_authors else "")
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
            # Without a PDF URL, fetch the open-access URL and check from the response type whether it is a document file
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
    """Keep the document at the given URL in the docs folder and extract its text. With --no-download, only extract from a temporary file.
    If a file with identical content exists, point to it and record duplicate; rename it with the rename command"""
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
    """Save the main text as a Markdown file with a YAML header in the pages folder. Pages without text get a reason and no file"""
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
    """Rename the file and update its saved-file value in the collection list. URLs and other values stay unchanged"""
    source = Path(args.file)
    source = source if source.is_absolute() else out_dir / source
    if not source.is_file():
        raise FileNotFoundError(f"file not found: {source}")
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
    # report when the name changed because of characters the operating system does not allow or the length limit
    return {"renamed": True, "from": old_rel, "to": new_rel, "name_adjusted": Path(new_rel).name != args.to,
            "index_records_updated": updated, "index_md": str(md_path)}


def cmd_bundle(args, out_dir):
    files = [p for sub in (SUBDIR_DOCS, SUBDIR_IMAGES, SUBDIR_PAGES) if (out_dir / sub).exists()
             for p in sorted((out_dir / sub).rglob("*")) if p.is_file()]
    files += [out_dir / name for name in (INDEX_MD, INDEX_JSON) if (out_dir / name).exists()]
    if not files:
        return {"bundled": False, "reason": "no collected files", "file_count": 0}
    # a bundle with the same name is a derived file made by this command, so overwrite it with the current collection
    zip_path = out_dir / f"{sanitize_filename(args.name)}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in files:
            zf.write(path, relative_to_out(out_dir, path))
    return {"bundled": True, "zip_path": str(zip_path), "file_count": len(files),
            "zip_bytes": zip_path.stat().st_size}


# ---------------------------------------------------------------------------
# Command line
# ---------------------------------------------------------------------------
def build_parser():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--out-dir", help=f"working folder (default: environment variable {OUT_DIR_ENV} or ./{DEFAULT_OUT_DIR})")
    common.add_argument("--user-agent", help="request identifier (default: skill name and version, contact environment variable)")
    common.add_argument("--robots", choices=["follow", "record"], default="follow",
                        help="robots.txt mode: follow skips disallowed URLs, record only records the result")
    common.add_argument("--interval", type=float, default=DEFAULT_HOST_INTERVAL_SEC,
                        help="minimum interval between requests to the same host (seconds)")
    common.add_argument("--lang", help="Accept-Language value (e.g. ko,en;q=0.8)")

    search_opts = argparse.ArgumentParser(add_help=False)
    search_opts.add_argument("--query", "-q", required=True)
    search_opts.add_argument("--region", "-r", default="wt-wt", help="comma-separated region codes (e.g. kr-kr,wt-wt)")
    search_opts.add_argument("--max-results", "-m", type=int, default=0, help="maximum results (0 = default for the type)")
    search_opts.add_argument("--backend", "-b", default=PRIMARY_BACKEND)
    search_opts.add_argument("--safesearch", "-ss", choices=["on", "moderate", "off"], default="moderate")
    search_opts.add_argument("--timelimit", "-tl", choices=list("dwmy"), default=None)

    ap = argparse.ArgumentParser(description="Source collection for planning and research")
    sub = ap.add_subparsers(dest="command", required=True)

    p = sub.add_parser("search", parents=[common, search_opts], help="web, news, and document file search")
    p.add_argument("--type", "-t", choices=["text", "news"], default="text")
    p.add_argument("--docs", action="store_true", help="search document file URLs only")
    p.add_argument("--doc-formats", default=DEFAULT_DOC_FORMATS,
                   help=f"document search formats ({', '.join(DOC_QUERY_TEMPLATES)})")
    p.add_argument("--enrich-chars", "-ec", type=int, default=ENRICH_CHARS, help="main text characters per result (0 = no limit)")
    p.add_argument("--no-enrich", action="store_true", help="record snippets only, without main text")
    p.add_argument("--no-download", action="store_true", help="turn off automatic document download")

    p = sub.add_parser("images", parents=[common, search_opts], help="image search and download")
    for opt in ("--size", "--color", "--type-image", "--layout", "--license-image"):
        p.add_argument(opt, default=None)
    p.add_argument("--no-download", action="store_true")

    p = sub.add_parser("videos", parents=[common, search_opts], help="video search")
    for opt in ("--resolution", "--duration", "--license-videos"):
        p.add_argument(opt, default=None)

    p = sub.add_parser("scholar", parents=[common], help="OpenAlex scholarly search")
    p.add_argument("--query", "-q", required=True)
    p.add_argument("--max-results", "-m", type=int, default=0)
    p.add_argument("--from-year", type=int)
    p.add_argument("--to-year", type=int)
    p.add_argument("--oa-only", action="store_true", help="only literature with open-access full text")
    p.add_argument("--download-oa", action="store_true", help="download open-access PDFs")

    p = sub.add_parser("fetch", parents=[common], help="main text extraction or file download for a given URL")
    p.add_argument("--url", "-u", required=True)
    p.add_argument("--max-chars", "-mc", type=int, default=0, help="main text characters in the result JSON (0 = no limit)")
    p.add_argument("--timeout", "-to", type=int, default=FETCH_TIMEOUT_SEC)
    p.add_argument("--no-download", action="store_true", help="extract text only, without keeping the document file")
    p.add_argument("--rename", help="name for the downloaded document file (with extension)")

    p = sub.add_parser("rename", parents=[common], help="rename a downloaded file")
    p.add_argument("--file", required=True, help="path relative to the working folder, or an absolute path")
    p.add_argument("--to", required=True, help="new file name")

    p = sub.add_parser("bundle", parents=[common], help="bundle collected files into one zip")
    p.add_argument("--name", default="paper-trail", help="zip file name (without extension)")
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
    except Exception as exc:  # noqa: BLE001 exit with the cause on unexpected errors
        import traceback
        traceback.print_exc(file=sys.stderr)
        print(json.dumps({"error": "failed", "detail": str(exc)}, ensure_ascii=False, indent=2))
        sys.exit(1)
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
