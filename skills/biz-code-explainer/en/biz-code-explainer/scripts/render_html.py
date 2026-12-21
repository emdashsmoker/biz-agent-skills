#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Em Dash Smoker
"""Render the code map as one HTML file.

Diagram pages are made as SVG and the code reference tables as HTML tables. No external file is referenced,
so this single file opens in a browser and prints to PDF.
The code map is verified before rendering, and only a map that passes is rendered as a final version.

Usage:
  python render_html.py <code map.json> --out <result.html> [--svg-dir <folder>] [--no-tables] [--draft]
Exit codes: 0 rendered, 1 verification failed, 2 input error or layout error
"""
from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path
from typing import Dict, List

sys.dont_write_bytecode = True   # Leave no run-time by-products in the skill folder.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from codemap_core import CodeMapError, prepare_output, tolerant_output  # noqa: E402
from codemap_layout import (BOX_PAD_X, BOX_PAD_Y, BULLET, HEADLINE_LINE_HEIGHT, KIND_STYLE, LINE_HEIGHT, PAGE_H, PAGE_W,  # noqa: E402
                            ROLE_STYLE, TEXT, Box, Document, Label, Page, build_document, bullet_indent, notice)
from verify_map import print_report  # noqa: E402

STROKE_W, CONNECTOR_W, RULE_W = 1.5, 1.6, 1.0
CORNER_RADIUS = 3
BASELINE_SHIFT = 0.35      # distance from the middle of the line box to the text baseline (em)
DASH_PATTERN = "6 4"
EXIT_OK, EXIT_UNVERIFIED, EXIT_ERROR = 0, 1, 2
# Characters that XML does not allow (control characters, unpaired surrogates). If a file name or identifier holds one,
# the SVG file cannot be read as XML and conversion tools cannot open the page, so they are removed when rendering.
XML_FORBIDDEN = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]")
SVG_FILE_PATTERN = "page-*.svg"


def escape(text: str) -> str:
    """Remove characters forbidden in XML from a string for HTML and SVG, and escape special characters."""
    return html.escape(XML_FORBIDDEN.sub("", text))


def _baseline(line_top: float, size: float) -> float:
    return line_top + size * (LINE_HEIGHT / 2 + BASELINE_SHIFT)


def _text(x: float, y: float, size: float, fill: str, content: str, bold: bool = False,
          anchor: str = "start") -> str:
    weight = ' font-weight="700"' if bold else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size:.1f}" fill="{fill}"{weight} '
            f'text-anchor="{anchor}">{content}</text>')


def _box_svg(box: Box, theme: Dict[str, str], linked: bool) -> List[str]:
    style = KIND_STYLE[box.kind]
    dash = f' stroke-dasharray="{DASH_PATTERN}"' if style.dashed else ""
    # The link on a box goes to the code reference tables in the same document. A document rendered without the tables has no target, so it gets no link.
    out = [f'<a href="#trace-{escape(box.node_id)}">' if linked else "<g>",
           f'<rect x="{box.x:.1f}" y="{box.y:.1f}" width="{box.w:.1f}" height="{box.h:.1f}" rx="{CORNER_RADIUS}" '
           f'fill="{theme[style.fill]}" stroke="{theme[style.stroke]}" stroke-width="{STROKE_W}"{dash}/>']
    x = box.x + BOX_PAD_X * box.scale
    cursor = box.y + BOX_PAD_Y * box.scale
    for block in box.blocks:
        role = ROLE_STYLE[block.role]
        size = role.size * box.scale
        cursor += role.gap_before * box.scale
        line_x = x + (bullet_indent(size) if block.bullet else 0.0)
        if block.bullet and block.lines:
            out.append(_text(x, _baseline(cursor, size), size, theme[role.color], BULLET, role.bold))
        for index, line in enumerate(block.lines):
            content = escape(line)
            if index == 0 and block.prefix and line.startswith(block.prefix):
                rest = escape(line[len(block.prefix):])
                content = f'<tspan fill="{theme["deep"]}">{escape(block.prefix)}</tspan>{rest}'
            out.append(_text(line_x, _baseline(cursor, size), size, theme[role.color], content, role.bold))
            cursor += size * LINE_HEIGHT
    out.append("</a>" if linked else "</g>")
    return out


def _label_svg(label: Label, theme: Dict[str, str]) -> List[str]:
    anchor = {"left": "start", "right": "end", "center": "middle"}[label.align]
    x = {"left": label.x, "right": label.x + label.w, "center": label.x + label.w / 2}[label.align]
    line_height = HEADLINE_LINE_HEIGHT if label.role == "headline" else LINE_HEIGHT
    return [_text(x, _baseline(label.y + index * label.size * line_height, label.size), label.size,
                  theme[label.color], escape(line), label.bold, anchor)
            for index, line in enumerate(label.lines)]


def page_svg(page: Page, document: Document) -> str:
    theme = document.theme
    marker = f"arrow-p{page.number}"
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PAGE_W} {PAGE_H}" width="{PAGE_W}" height="{PAGE_H}" '
           f'font-family="{escape(theme["font_stack"])}">',
           f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
           f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{theme["deep"]}"/></marker></defs>',
           f'<rect width="{PAGE_W}" height="{PAGE_H}" fill="{theme["paper"]}"/>']
    for rule in page.rules:
        out.append(f'<line x1="{rule.x1:.1f}" y1="{rule.y1:.1f}" x2="{rule.x2:.1f}" y2="{rule.y2:.1f}" '
                   f'stroke="{theme["light"]}" stroke-width="{RULE_W}"/>')
    for box in page.boxes:
        out.extend(_box_svg(box, theme, linked=bool(document.tables)))
    for connector in page.connectors:
        points = " ".join(f"{x:.1f},{y:.1f}" for x, y in connector.points)
        out.append(f'<polyline points="{points}" fill="none" stroke="{theme["deep"]}" stroke-width="{CONNECTOR_W}" '
                   f'marker-end="url(#{marker})"/>')
    for swatch in page.swatches:
        style = KIND_STYLE[swatch.kind]
        dash = f' stroke-dasharray="{DASH_PATTERN}"' if style.dashed else ""
        out.append(f'<rect x="{swatch.x:.1f}" y="{swatch.y:.1f}" width="{swatch.size}" height="{swatch.size}" rx="2" '
                   f'fill="{theme[style.fill]}" stroke="{theme[style.stroke]}" stroke-width="{STROKE_W}"{dash}/>')
    for label in page.labels:
        out.extend(_label_svg(label, theme))
    out.append("</svg>")
    return "\n".join(out)


CSS = """
*{box-sizing:border-box}
body{margin:0;background:%(faint)s;color:%(ink)s;font-family:%(font_stack)s}
.page{width:1280px;max-width:100%%;margin:24px auto;background:%(paper)s}
.page svg{display:block;width:100%%;height:auto}
.trace{width:1280px;max-width:100%%;margin:24px auto;padding:48px;background:%(paper)s}
.trace h1{font-size:30px;margin:0 0 24px}
.trace h2{font-size:20px;margin:36px 0 12px;color:%(deep)s;break-after:avoid}
table{width:100%%;border-collapse:collapse;font-size:16px;line-height:1.45}
th,td{text-align:left;vertical-align:top;padding:8px 10px;border-bottom:1px solid %(mid)s;word-break:keep-all;overflow-wrap:anywhere}
th{background:%(faint)s;font-weight:700}
thead{display:table-header-group}
tr{break-inside:avoid}
a{color:%(deep)s;text-decoration:none}
tr:target{background:%(light)s}
@page diagram{size:1280px 720px;margin:0}
@page trace{size:1280px 720px;margin:48px}
@media print{
 body{background:%(paper)s}
 .page{page:diagram;margin:0;width:1280px;height:720px;break-after:page}
 .trace{page:trace;margin:0;padding:0;width:auto}
}
"""


def _soft_breaks(escaped: str) -> str:
    """Insert allowed break points so that paths and identifiers break after a separator first."""
    return re.sub(r"([/_.])(?=[A-Za-z0-9])", r"\1<wbr>", escaped)


def _table_html(table, document: Document) -> List[str]:
    out = [f"<h2>{escape(table.title)}</h2>", "<table><colgroup>"]
    out += [f'<col style="width:{fraction * 100:.0f}%">' for fraction in table.fractions]
    out.append("</colgroup><thead><tr>" + "".join(f"<th>{escape(c)}</th>" for c in table.columns) + "</tr></thead><tbody>")
    for index, row in enumerate(table.rows):
        row_id = table.row_ids[index] if index < len(table.row_ids) else None
        cells = [_soft_breaks(escape(cell)).replace("\n", "<br>") for cell in row]
        if row_id:
            cells[0] = f'<a href="#page-{document.node_page[row_id]}">{cells[0]}</a>'
        attribute = f' id="trace-{escape(row_id)}"' if row_id else ""
        out.append(f"<tr{attribute}>" + "".join(f"<td>{cell}</td>" for cell in cells) + "</tr>")
    out.append("</tbody></table>")
    return out


def document_html(document: Document, svgs: List[str], trace_title: str) -> str:
    out = ["<!doctype html>", f'<html lang="{escape(document.language)}"><head><meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width,initial-scale=1">',
           f"<title>{escape(document.title)}</title>", f"<style>{CSS % document.theme}</style></head><body>"]
    for page, svg in zip(document.pages, svgs):
        out.append(f'<section class="page" id="page-{page.number}">{svg}</section>')
    if document.tables:
        out.append(f'<section class="trace"><h1>{escape(document.title)} {escape(trace_title)}</h1>')
        for table in document.tables:
            out.extend(_table_html(table, document))
        out.append("</section>")
    out.append("</body></html>")
    return "\n".join(out)


def main() -> int:
    tolerant_output()
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("map", help="code map JSON file")
    parser.add_argument("--out", required=True, help="path of the output HTML file")
    parser.add_argument("--svg-dir", help="folder for the SVG file of each page")
    parser.add_argument("--draft", action="store_true", help="render a map that fails verification with a draft mark")
    parser.add_argument("--no-tables", action="store_true", help="render only the diagram pages without the code reference tables")
    args = parser.parse_args()
    try:
        document, report = build_document(Path(args.map).resolve(), allow_draft=args.draft)
    except CodeMapError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return EXIT_ERROR
    if document is None:
        print_report(report)
        print("Rendering runs after verification passes (use --draft for a review draft)", file=sys.stderr)
        return EXIT_UNVERIFIED
    if args.no_tables:
        document.tables = []
    svgs = [page_svg(page, document) for page in document.pages]
    prepare_output(args.out).write_text(document_html(document, svgs, TEXT[document.language]["trace"]), encoding="utf-8")
    if args.svg_dir:
        svg_dir = Path(args.svg_dir)
        svg_dir.mkdir(parents=True, exist_ok=True)
        written = set()
        for page, svg in zip(document.pages, svgs):
            svg_path = svg_dir / f"page-{page.number:02d}.svg"
            svg_path.write_text(svg, encoding="utf-8")
            written.add(svg_path.name)
        # Page files left from an earlier rendering with more pages can be mistaken for pages of this diagram and converted with them.
        leftover = sorted(path.name for path in svg_dir.glob(SVG_FILE_PATTERN) if path.name not in written)
        if leftover:
            notice(f"The SVG folder holds page files that this rendering did not create: {', '.join(leftover)} (if they are from an earlier rendering, delete them before converting)")
    state = "final" if document.verified else f"draft ({len(report.errors)} verification errors)"
    print(f"Rendered: {args.out} ({len(document.pages)} diagram pages, {state})")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
