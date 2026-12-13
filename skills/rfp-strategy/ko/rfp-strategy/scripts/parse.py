#!/usr/bin/env python3
"""
문서 파일을 마크다운(.md)으로 변환한다.

엔진 매핑
    PDF  -> markitdown(본문) + pdfplumber(표, 표가 있을 때만 별도 파일)
    HWPX -> python-hwpx-automation to_markdown -> python-hwpx TextExtractor -> BeautifulSoup XML 해석
    HWP  -> python-hwpx-automation to_markdown -> rhwp로 HWPX 변환 후 HWPX 경로 -> pyhwp hwp5txt
    기타 -> markitdown

사용법
    python parse.py <입력 파일> <출력 파일.md>
    python parse.py <입력 파일> <출력 폴더> --chunk [--chunk-size 2000]

한컴 공개 문서 고지
    본 제품은 한컴의 HWP 문서 파일(.hwp) 공개 문서를 참고하여 개발하였습니다.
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
from typing import Optional

# ---------------------------------------------------------------------------
# 설정값
# ---------------------------------------------------------------------------
DEFAULT_CHUNK_SIZE = 2000          # 청크 기본 글자 수
CHUNK_OVERSIZE_RATIO = 1.5         # 제목 단위 청크가 이 배수를 넘으면 문단 단위로 다시 나눔
HWP5TXT_TIMEOUT_SEC = 60           # hwp5txt 실행 제한 시간
# python-hwpx와 python-hwpx-automation의 지원 범위 (하한 이상, 상한 미만).
# 두 패키지는 공개 이름을 major 경계에서만 삭제하므로 상한은 다음 major. 하한은 이 스크립트의 동작을 확인한 버전
HWPX_VERSION_RANGE = ("7.3.1", "8")
HWPX_AUTOMATION_VERSION_RANGE = ("8.3.1", "9")
HWPX_PIP_SPEC = '"python-hwpx>={},<{}" "python-hwpx-automation>={},<{}"'.format(
    *HWPX_VERSION_RANGE, *HWPX_AUTOMATION_VERSION_RANGE)
HWPX_FALLBACK_NOTE = "표가 마크다운 표로 나오지 않을 수 있음"

# rhwp(https://github.com/edwardkim/rhwp)의 HWP -> HWPX 변환 명령. rhwp는 명령 이름이 바뀔 수 있으므로
# 이 이름이 현 버전에 없으면 `rhwp --help`에서 같은 기능의 명령을 찾아 교체 (v0.9.2 확인)
RHWP_HWPX_COMMAND = "export-hwpx"
RHWP_TIMEOUT_SEC = 300
# SKILL.md의 rhwp 확보 절차가 릴리스 바이너리를 두는 폴더. PATH에 없어도 이 폴더에서 찾음
RHWP_LOCAL_BIN = Path.home() / ".local" / "bin"

MARKITDOWN_FORMATS = {
    ".docx", ".doc", ".pptx", ".ppt", ".xlsx", ".xls",
    ".csv", ".json", ".xml", ".html", ".htm", ".txt", ".epub",
    ".jpg", ".jpeg", ".png", ".gif", ".webp", ".wav", ".mp3", ".zip",
}


# ---------------------------------------------------------------------------
# 형식 판별
# ---------------------------------------------------------------------------
def detect_format(filepath: str) -> str:
    ext = Path(filepath).suffix.lower()
    if ext == ".hwpx":
        return "hwpx"
    if ext == ".hwp":
        return "hwp"
    if ext == ".pdf":
        return "pdf"
    if ext in MARKITDOWN_FORMATS:
        return "markitdown"
    return "unknown"


# ---------------------------------------------------------------------------
# PDF: 본문은 markitdown, 표는 pdfplumber
# ---------------------------------------------------------------------------
def parse_pdf(filepath: str) -> tuple:
    """PDF 본문을 추출한다. 표 구조는 보존되지 않으므로 표는 extract_pdf_tables가 맡는다."""
    return parse_with_markitdown(filepath), "markitdown"


def extract_pdf_tables(filepath: str) -> Optional[str]:
    """PDF의 표를 마크다운 표로 반환한다. 표가 없으면 None을 반환한다."""
    import pdfplumber

    all_tables_md = []
    with pdfplumber.open(filepath) as pdf:
        for page_num, page in enumerate(pdf.pages, 1):
            for tbl_num, tbl in enumerate(page.extract_tables(), 1):
                md = _table_to_md(tbl)
                if md:
                    all_tables_md.append(f"### Page {page_num} Table {tbl_num}\n\n{md}")
    return "\n\n".join(all_tables_md) if all_tables_md else None


# ---------------------------------------------------------------------------
# markitdown 공통
# ---------------------------------------------------------------------------
def parse_with_markitdown(filepath: str) -> str:
    from markitdown import MarkItDown

    result = MarkItDown(enable_plugins=False).convert(filepath)
    return result.text_content or ""


# ---------------------------------------------------------------------------
# HWPX: 표를 마크다운 표로 바로 만드는 to_markdown을 먼저 쓴다
# ---------------------------------------------------------------------------
def parse_hwpx(filepath: str) -> tuple:
    """앞 엔진이 오류를 내거나 빈 결과를 내면 다음 엔진으로 넘어간다."""
    engines = [
        (hwpx_to_markdown, "python-hwpx-automation/to_markdown"),
        (_parse_hwpx_text_extractor, "python-hwpx/TextExtractor"),
    ]
    failures, result = [], None
    for func, name in engines:
        try:
            text = func(filepath)
        except Exception as e:
            failures.append(f"{name} 실패: {e}")
            print(f"[INFO] {failures[-1]}", file=sys.stderr)
            continue
        if text and text.strip():
            result = (text, name)
            break
        failures.append(f"{name} 결과 없음")
        print(f"[INFO] {failures[-1]}", file=sys.stderr)
    if result is None:
        result = (_parse_hwpx_xml(filepath), "BeautifulSoup/XML")
    if failures:   # 1순위가 아닌 경로의 결과
        print(f"[WARN] {result[1]} 경로로 변환 (1순위 {failures[0]}). {HWPX_FALLBACK_NOTE}", file=sys.stderr)
    return result


def version_numbers(version):
    return tuple(int(n) for n in version.split("+")[0].split(".") if n.isdigit())


def hwpx_version_supported(version):
    """python-hwpx 버전이 HWPX_VERSION_RANGE 안인지 확인. 번호를 읽을 수 없는 버전 문자열은 판별하지 않고 통과"""
    found = version_numbers(version)
    low, high = (version_numbers(v) for v in HWPX_VERSION_RANGE)
    return len(found) < 2 or low <= found < high


def hwpx_to_markdown(path):
    """표를 마크다운 표로 내는 1순위 경로"""
    try:
        import hwpx
        if not hwpx_version_supported(hwpx.__version__):
            raise ImportError(f"python-hwpx {hwpx.__version__}은 지원 범위 밖")
        from hwpx_automation.markdown import to_markdown
    except ImportError as exc:
        # 설치 상태가 원인인 실패는 설치 명령을 붙여 알리고 다음 경로로 넘김
        raise RuntimeError(f"{exc}. 설치 명령: pip install {HWPX_PIP_SPEC}") from exc
    return to_markdown(str(path), include_tables=True)


def _parse_hwpx_text_extractor(filepath: str) -> str:
    from hwpx.tools.text_extractor import TextExtractor

    with TextExtractor(filepath) as ext:
        return ext.extract_text(
            paragraph_separator="\n\n", skip_empty=True,
            include_nested=True, object_behavior="skip", preserve_breaks=True,
        )


def _parse_hwpx_xml(filepath: str) -> str:
    """HWPX는 ZIP 안의 XML이므로 section XML을 직접 읽는다."""
    import zipfile
    from bs4 import BeautifulSoup

    texts, tables_md = [], []
    with zipfile.ZipFile(filepath, "r") as zf:
        sections = sorted(n for n in zf.namelist()
                          if n.startswith("Contents/section") and n.endswith(".xml"))
        for name in sections:
            soup = BeautifulSoup(zf.read(name).decode("utf-8"), "lxml-xml")
            for p in soup.find_all("hp:p"):
                t = p.get_text(strip=True)
                if t:
                    texts.append(t)
            for tbl in soup.find_all("hp:tbl"):
                rows = [[c.get_text(strip=True) for c in r.find_all("hp:tc")]
                        for r in tbl.find_all("hp:tr")]
                if rows:
                    tables_md.append(_rows_to_md(rows))
    body = "\n\n".join(texts)
    if tables_md:
        body += "\n\n" + "\n\n".join(tables_md)
    return body


# ---------------------------------------------------------------------------
# HWP: to_markdown이 기본, 실패하면 rhwp의 HWPX 변환, 다시 실패하면 pyhwp
# ---------------------------------------------------------------------------
def parse_hwp(filepath: str) -> tuple:
    """python-hwpx는 HWP 5.0 파일도 열 수 있으므로 표를 마크다운 표로 내는 to_markdown을 먼저 시도한다."""
    engines = [
        (hwpx_to_markdown, "python-hwpx-automation/to_markdown"),
        (_parse_hwp_rhwp, "rhwp/export-hwpx"),
        (_parse_hwp_pyhwp, "pyhwp/hwp5txt"),
    ]
    failures = []
    for func, name in engines:
        try:
            text = func(filepath)
        except Exception as e:
            failures.append(f"{name} 실패: {e}")
            print(f"[INFO] {failures[-1]}", file=sys.stderr)
            continue
        if text and text.strip():
            return text, name
        failures.append(f"{name} 결과 없음")
        print(f"[INFO] {failures[-1]}", file=sys.stderr)
    raise RuntimeError(" / ".join(failures))


def _find_rhwp() -> Optional[str]:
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


def _parse_hwp_rhwp(filepath: str) -> str:
    """rhwp로 HWP를 HWPX로 바꾼 뒤 HWPX 경로로 변환한다. 표가 마크다운 표로 나온다."""
    rhwp = _find_rhwp()
    if not rhwp:
        raise RuntimeError("rhwp 실행 파일 없음")
    with tempfile.TemporaryDirectory() as tmp:
        hwpx_path = Path(tmp) / (Path(filepath).stem + ".hwpx")
        result = subprocess.run([rhwp, RHWP_HWPX_COMMAND, filepath, str(hwpx_path)],
                                capture_output=True, text=True, timeout=RHWP_TIMEOUT_SEC)
        if result.returncode != 0 or not hwpx_path.exists():
            raise RuntimeError((result.stderr or result.stdout).strip()[-200:] or f"종료 코드 {result.returncode}")
        return parse_hwpx(str(hwpx_path))[0]


def _parse_hwp_pyhwp(filepath: str) -> str:
    """pyhwp의 hwp5txt를 별도 프로세스로 실행한다. 표는 <표>로 대체된다."""
    # 현재 파이썬으로 hwp5txt를 실행하여 PATH 설정과 무관하게 같은 환경의 pyhwp를 사용
    # hwp5txt는 UTF-8 바이트를 출력하므로 OS 기본 인코딩과 무관하게 UTF-8로 해독
    cmd = [sys.executable, "-c", "import sys; from hwp5.hwp5txt import main; sys.exit(main())", filepath]
    result = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace",
                            timeout=HWP5TXT_TIMEOUT_SEC)
    if result.returncode != 0:
        raise RuntimeError(f"hwp5txt 실패: {result.stderr.strip()[-200:]}")
    if not result.stdout.strip():
        raise RuntimeError("hwp5txt 출력이 비어 있음")
    return result.stdout


# ---------------------------------------------------------------------------
# 표와 텍스트 정리
# ---------------------------------------------------------------------------
def _clean_cell(text: Optional[str]) -> str:
    if not text:
        return ""
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    text = re.sub(r"[^\S\n]{2,}", " ", text)
    return text.strip()


def _table_to_md(table: list) -> str:
    if not table or not table[0]:
        return ""
    max_cols = max(len(r) for r in table)
    rows = []
    for row in table:
        cells = [_clean_cell(c).replace("\n", " ") for c in row]
        rows.append(cells + [""] * (max_cols - len(cells)))
    return _build_md_table(rows)


def _rows_to_md(rows: list) -> str:
    if not rows:
        return ""
    max_cols = max(len(r) for r in rows)
    return _build_md_table([r + [""] * (max_cols - len(r)) for r in rows])


def _build_md_table(rows: list) -> str:
    if not rows:
        return ""
    head = "| " + " | ".join(rows[0]) + " |"
    sep = "| " + " | ".join(["---"] * len(rows[0])) + " |"
    body = ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return "\n".join([head, sep] + body)


def postprocess(text: str) -> str:
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    text = re.sub(r"[^\S\n]{2,}", " ", text)
    text = text.replace("\f", "\n\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def build_metadata(source, fmt, engine, char_count, chunk_idx=None, total=None) -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    lines = ["---", f"source: {source}", f"format: {fmt}", f"parsed_at: {now}",
             f"engine: {engine}", f"char_count: {char_count}"]
    if chunk_idx is not None:
        lines.append(f"chunk: {chunk_idx}")
    if total is not None:
        lines.append(f"total_chunks: {total}")
    lines.append("---")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 청크 분할: 제목 단위로 묶고, 너무 긴 묶음은 문단 단위로 다시 나눈다
# ---------------------------------------------------------------------------
def chunk_by_heading(text: str, size: int = DEFAULT_CHUNK_SIZE) -> list:
    pat = re.compile(r"^(#{1,6}\s)", re.MULTILINE)
    parts = pat.split(text)
    sections, i = [], 0
    while i < len(parts):
        if pat.match(parts[i]) and i + 1 < len(parts):
            sections.append(parts[i] + parts[i + 1])
            i += 2
        else:
            if parts[i].strip():
                sections.append(parts[i])
            i += 1

    chunks, cur = [], ""
    for sec in sections:
        if len(cur) + len(sec) > size and cur.strip():
            chunks.append(cur.strip())
            cur = sec
        else:
            cur = cur + "\n\n" + sec if cur else sec
    if cur.strip():
        chunks.append(cur.strip())

    final = []
    for c in chunks:
        if len(c) <= size * CHUNK_OVERSIZE_RATIO:
            final.append(c)
            continue
        sub = ""
        for p in c.split("\n\n"):
            if len(sub) + len(p) > size and sub.strip():
                final.append(sub.strip())
                sub = p
            else:
                sub = sub + "\n\n" + p if sub else p
        if sub.strip():
            final.append(sub.strip())
    return final if final else [text]


# ---------------------------------------------------------------------------
# 실행
# ---------------------------------------------------------------------------
def parse(filepath: str, fmt: str) -> tuple:
    if fmt == "hwpx":
        return parse_hwpx(filepath)
    if fmt == "hwp":
        return parse_hwp(filepath)
    if fmt == "pdf":
        return parse_pdf(filepath)
    return parse_with_markitdown(filepath), "markitdown"


def write_outputs(args, text: str, src: str, stem: str, ext: str, engine: str) -> None:
    if args.chunk:
        out_dir = Path(args.output)
        out_dir.mkdir(parents=True, exist_ok=True)
        chunks = chunk_by_heading(text, args.chunk_size)
        print(f"[INFO] 청크: {len(chunks)}개")
        for idx, chunk in enumerate(chunks, 1):
            meta = build_metadata(src, ext, engine, len(chunk), idx, len(chunks))
            (out_dir / f"{stem}_chunk_{idx:03d}.md").write_text(meta + "\n\n" + chunk, encoding="utf-8")
    else:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(build_metadata(src, ext, engine, len(text)) + "\n\n" + text, encoding="utf-8")
        print(f"[INFO] 저장: {out}")


def write_pdf_tables(args, src: str, stem: str, ext: str) -> None:
    try:
        tables_md = extract_pdf_tables(args.input)
    except Exception as e:
        print(f"[WARN] 표 추출 실패: {e}", file=sys.stderr)
        return
    if not tables_md:
        print("[INFO] PDF 안에 표 없음(표 파일 미생성)")
        return
    base = Path(args.output) if args.chunk else Path(args.output).parent
    tbl_path = base / f"{stem}_tables.md"
    meta = build_metadata(src, ext, "pdfplumber", len(tables_md))
    tbl_path.write_text(meta + "\n\n" + tables_md, encoding="utf-8")
    print(f"[INFO] 표 파일: {tbl_path}")


def main():
    ap = argparse.ArgumentParser(description="문서 파일을 마크다운으로 변환")
    ap.add_argument("input", help="입력 파일 경로")
    ap.add_argument("output", help="출력 파일 경로 또는 청크 출력 폴더")
    ap.add_argument("--chunk", action="store_true", help="제목 단위로 나눠 여러 파일로 저장")
    ap.add_argument("--chunk-size", type=int, default=DEFAULT_CHUNK_SIZE)
    args = ap.parse_args()

    if not os.path.exists(args.input):
        print(f"[ERROR] 파일 없음: {args.input}", file=sys.stderr)
        sys.exit(1)

    fmt = detect_format(args.input)
    if fmt == "unknown":
        print(f"[ERROR] 지원하지 않는 형식: {Path(args.input).suffix}", file=sys.stderr)
        sys.exit(1)

    src = Path(args.input).name
    stem = Path(args.input).stem
    ext = Path(args.input).suffix.lower().lstrip(".")
    print(f"[INFO] 입력: {src} | 형식: {fmt}")

    try:
        text, engine = parse(args.input, fmt)
    except Exception as e:
        print(f"[ERROR] 변환 실패: {e}", file=sys.stderr)
        sys.exit(1)

    text = postprocess(text)
    print(f"[INFO] 엔진: {engine} | 글자 수: {len(text):,}")
    if not text:
        print("[WARN] 추출된 텍스트 없음. 스캔 이미지 문서이면 OCR이 필요함", file=sys.stderr)

    write_outputs(args, text, src, stem, ext, engine)
    if fmt == "pdf":
        write_pdf_tables(args, src, stem, ext)
    print("[INFO] 완료")


if __name__ == "__main__":
    main()
