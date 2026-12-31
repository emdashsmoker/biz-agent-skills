#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Em Dash Smoker
"""Render the code map as an editable PPTX.

Uses the same layout calculation as the HTML output and draws boxes, lines, text and tables
with native PowerPoint shapes. Requires the python-pptx package.
The code map is verified before rendering, and only a map that passes is rendered as a final version.

Usage:
  python render_pptx.py <code map.json> --out <result.pptx> [--no-tables] [--draft]
Exit codes: 0 rendered, 1 verification failed, 2 input error or layout error
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Dict, List, Tuple

sys.dont_write_bytecode = True   # Leave no run-time by-products in the skill folder.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from codemap_core import CodeMapError, prepare_output, tolerant_output  # noqa: E402
from codemap_layout import (BOX_PAD_X, BOX_PAD_Y, BULLET, HEADLINE_LINE_HEIGHT, HEADLINE_SIZE, HEADLINE_Y,  # noqa: E402
                            EYEBROW_SIZE, KIND_STYLE, LINE_HEIGHT, MARGIN_BOTTOM, MARGIN_TOP, MARGIN_X,
                            PAGE_H, PAGE_W, ROLE_STYLE, TEXT, Box, Document, Label, Page, Table,
                            build_document, bullet_indent, wrap_text)
from verify_map import print_report  # noqa: E402

try:
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.dml import MSO_LINE
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
    from pptx.oxml.ns import qn
    from pptx.util import Emu, Pt
except ImportError:
    print("Error: the python-pptx package is required (install python-pptx with the package manager of this environment)", file=sys.stderr)
    sys.exit(2)

EMU_PER_UNIT = 9525          # The coordinate unit is 1/96 inch, and 1 inch is 914400 EMU
PT_PER_UNIT = 0.75
STROKE_PT, CONNECTOR_PT, RULE_PT = 1.1, 1.2, 0.75
TABLE_FONT, TABLE_CELL_PAD, TABLE_ROW_PAD = 16, 10, 12
TABLE_TITLE_GAP = 14
BLANK_LAYOUT_INDEX = 6
EXIT_OK, EXIT_UNVERIFIED, EXIT_ERROR = 0, 1, 2


def emu(value: float) -> "Emu":
    return Emu(int(round(value * EMU_PER_UNIT)))


def rgb(hex_color: str) -> "RGBColor":
    return RGBColor.from_string(hex_color.lstrip("#").upper())


def _style_run(run, family: str, size: float, bold: bool, color: str) -> None:
    run.font.size = Pt(size * PT_PER_UNIT)
    run.font.bold = bold
    run.font.color.rgb = rgb(color)
    run.font.name = family
    # python-pptx sets only the Latin font, so the East Asian font used for Korean text is added directly.
    properties = run._r.get_or_add_rPr()
    east_asian = properties.makeelement(qn("a:ea"), {"typeface": family})
    properties.append(east_asian)


def _style_paragraph(paragraph, size: float, line_height: float, gap_before: float = 0.0,
                     align: str = "left") -> None:
    # Line spacing is set to a fixed value to remove the line height difference between PowerPoint and LibreOffice.
    paragraph.line_spacing = Pt(size * line_height * PT_PER_UNIT)
    paragraph.space_before = Pt(gap_before * PT_PER_UNIT)
    paragraph.alignment = {"left": PP_ALIGN.LEFT, "right": PP_ALIGN.RIGHT, "center": PP_ALIGN.CENTER}[align]


def _prepare_frame(frame, pad_x: float, pad_y: float) -> None:
    frame.word_wrap = True
    frame.auto_size = MSO_AUTO_SIZE.NONE
    frame.vertical_anchor = MSO_ANCHOR.TOP
    frame.margin_left = frame.margin_right = emu(pad_x)
    frame.margin_top = frame.margin_bottom = emu(pad_y)


def _strip_theme_style(shape) -> None:
    """Remove the theme style reference of a shape.

    The theme style holds a shadow, and some renderers ignore the setting that turns the shadow off.
    Without the reference, only the fill and line set here remain.
    """
    style = shape._element.find(qn("p:style"))
    if style is not None:
        shape._element.remove(style)


def _apply_kind(shape, kind: str, theme: Dict[str, str]) -> None:
    style = KIND_STYLE[kind]
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(theme[style.fill])
    shape.line.color.rgb = rgb(theme[style.stroke])
    shape.line.width = Pt(STROKE_PT)
    if style.dashed:
        shape.line.dash_style = MSO_LINE.DASH
    _strip_theme_style(shape)


def add_box(slide, box: Box, theme: Dict[str, str]) -> None:
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, emu(box.x), emu(box.y), emu(box.w), emu(box.h))
    shape.name = f"node {box.node_id}"
    _apply_kind(shape, box.kind, theme)
    frame = shape.text_frame
    _prepare_frame(frame, BOX_PAD_X * box.scale, BOX_PAD_Y * box.scale)
    for index, block in enumerate(box.blocks):
        role = ROLE_STYLE[block.role]
        size = role.size * box.scale
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        _style_paragraph(paragraph, size, LINE_HEIGHT, role.gap_before * box.scale)
        if block.bullet:
            _set_bullet(paragraph, bullet_indent(size))
        text = block.text
        if block.prefix and text.startswith(block.prefix):
            _style_run(_add_run(paragraph, block.prefix), theme["font_family"], size, role.bold, theme["deep"])
            text = text[len(block.prefix):]
        _style_run(_add_run(paragraph, text), theme["font_family"], size, role.bold, theme[role.color])


def _set_bullet(paragraph, indent: float) -> None:
    """Turn a paragraph into a list item. Sets a hanging indent so that lines after the first are indented by the bullet width."""
    properties = paragraph._p.get_or_add_pPr()
    properties.set("marL", str(int(emu(indent))))
    properties.set("indent", str(-int(emu(indent))))
    properties.append(properties.makeelement(qn("a:buChar"), {"char": BULLET}))


def _add_run(paragraph, text: str):
    run = paragraph.add_run()
    run.text = text
    return run


def add_label(slide, label: Label, theme: Dict[str, str]) -> None:
    line_height = HEADLINE_LINE_HEIGHT if label.role == "headline" else LINE_HEIGHT
    height = max(len(label.lines), 1) * label.size * line_height
    shape = slide.shapes.add_textbox(emu(label.x), emu(label.y), emu(label.w), emu(height))
    frame = shape.text_frame
    _prepare_frame(frame, 0, 0)
    for index, line in enumerate(label.lines):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        _style_paragraph(paragraph, label.size, line_height, align=label.align)
        _style_run(_add_run(paragraph, line), theme["font_family"], label.size, label.bold, theme[label.color])


def add_line(slide, points: List[Tuple[float, float]], color: str, width_pt: float, arrow: bool) -> None:
    # A freeform shape is used to draw the bent line exactly along its coordinates.
    start_x, start_y = points[0]
    builder = slide.shapes.build_freeform(emu(start_x), emu(start_y))
    builder.add_line_segments([(emu(x), emu(y)) for x, y in points[1:]], close=False)
    shape = builder.convert_to_shape()
    shape.fill.background()
    shape.line.color.rgb = rgb(color)
    shape.line.width = Pt(width_pt)
    _strip_theme_style(shape)
    if arrow:
        line = shape.line._get_or_add_ln()
        line.append(line.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"}))


def add_page(presentation, page: Page, document: Document) -> None:
    theme = document.theme
    slide = presentation.slides.add_slide(presentation.slide_layouts[BLANK_LAYOUT_INDEX])
    for rule in page.rules:
        add_line(slide, [(rule.x1, rule.y1), (rule.x2, rule.y2)], theme["light"], RULE_PT, arrow=False)
    for box in page.boxes:
        add_box(slide, box, theme)
    for connector in page.connectors:
        add_line(slide, connector.points, theme["deep"], CONNECTOR_PT, arrow=True)
    for swatch in page.swatches:
        shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, emu(swatch.x), emu(swatch.y),
                                       emu(swatch.size), emu(swatch.size))
        _apply_kind(shape, swatch.kind, theme)
    for label in page.labels:
        add_label(slide, label, theme)


# ---------------------------------------------------------------- code reference tables
def _wrap_cell(text: str, width: float) -> List[str]:
    lines: List[str] = []
    for part in text.split("\n"):
        lines.extend(wrap_text(part, width - 2 * TABLE_CELL_PAD, TABLE_FONT))
    return lines


def _split_rows(table: Table, widths: List[float], max_lines: int) -> List[List[List[str]]]:
    """Split table rows into lines, then split any row longer than a page into several rows."""
    rows: List[List[List[str]]] = []
    for row in table.rows:
        cells = [_wrap_cell(cell, widths[index]) for index, cell in enumerate(row)]
        tallest = max(len(cell) for cell in cells)
        for start in range(0, tallest, max_lines):
            rows.append([cell[start:start + max_lines] for cell in cells])
    return rows


def _row_height(cells: List[List[str]]) -> float:
    return max(max(len(cell) for cell in cells), 1) * TABLE_FONT * LINE_HEIGHT + TABLE_ROW_PAD


def _paginate(rows: List[List[List[str]]], header_height: float, available: float) -> List[List[List[List[str]]]]:
    pages, current, used = [], [], header_height
    for row in rows:
        height = _row_height(row)
        if current and used + height > available:
            pages.append(current)
            current, used = [], header_height
        current.append(row)
        used += height
    if current:
        pages.append(current)
    return pages


def _fill_cell(cell, lines: List[str], theme: Dict[str, str], bold: bool, fill: str) -> None:
    cell.fill.solid()
    cell.fill.fore_color.rgb = rgb(theme[fill])
    cell.margin_left = cell.margin_right = emu(TABLE_CELL_PAD)
    cell.margin_top = cell.margin_bottom = emu(TABLE_ROW_PAD / 2)
    cell.vertical_anchor = MSO_ANCHOR.TOP
    frame = cell.text_frame
    frame.word_wrap = True
    for index, line in enumerate(lines or [""]):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        _style_paragraph(paragraph, TABLE_FONT, LINE_HEIGHT)
        _style_run(_add_run(paragraph, line), theme["font_family"], TABLE_FONT, bold, theme["ink"])
    # Row divider. In a table style, border elements must come before fill elements.
    properties = cell._tc.get_or_add_tcPr()
    for position, tag in enumerate(("a:lnT", "a:lnB")):
        border = properties.makeelement(qn(tag), {"w": str(int(Pt(RULE_PT))), "cap": "flat", "cmpd": "sng", "algn": "ctr"})
        solid = border.makeelement(qn("a:solidFill"), {})
        solid.append(solid.makeelement(qn("a:srgbClr"), {"val": theme["mid"].lstrip("#").upper()}))
        border.append(solid)
        properties.insert(position, border)


def add_table_slides(presentation, table: Table, document: Document, words: Dict[str, str]) -> int:
    theme = document.theme
    content_w = PAGE_W - 2 * MARGIN_X
    widths = [content_w * fraction / sum(table.fractions) for fraction in table.fractions]
    title_y = HEADLINE_Y
    table_y = title_y + HEADLINE_SIZE * HEADLINE_LINE_HEIGHT + TABLE_TITLE_GAP
    available = PAGE_H - MARGIN_BOTTOM - table_y
    header_height = _row_height([[column] for column in table.columns])
    max_lines = int((available - header_height - TABLE_ROW_PAD) // (TABLE_FONT * LINE_HEIGHT))
    chunks = _paginate(_split_rows(table, widths, max_lines), header_height, available)
    for index, chunk in enumerate(chunks):
        slide = presentation.slides.add_slide(presentation.slide_layouts[BLANK_LAYOUT_INDEX])
        add_label(slide, Label("eyebrow", MARGIN_X, MARGIN_TOP, content_w, EYEBROW_SIZE,
                               [f"{document.title} ({words['trace']})"], bold=True, color="deep"), theme)
        title = table.title if index == 0 else f"{table.title} {words['continued']}"
        add_label(slide, Label("headline", MARGIN_X, title_y, content_w, HEADLINE_SIZE, [title], bold=True), theme)
        height = header_height + sum(_row_height(row) for row in chunk)
        frame = slide.shapes.add_table(len(chunk) + 1, len(table.columns), emu(MARGIN_X), emu(table_y),
                                       emu(content_w), emu(height))
        # Turn off the banding of the default table style and set the fill of each cell directly.
        table_properties = frame._element.graphic.graphicData.tbl.tblPr
        table_properties.set("bandRow", "0")
        table_properties.set("firstRow", "0")
        grid = frame.table
        for column_index, width in enumerate(widths):
            grid.columns[column_index].width = emu(width)
        grid.rows[0].height = emu(header_height)
        for column_index, column in enumerate(table.columns):
            _fill_cell(grid.cell(0, column_index), [column], theme, bold=True, fill="faint")
        for row_index, row in enumerate(chunk, start=1):
            grid.rows[row_index].height = emu(_row_height(row))
            for column_index, lines in enumerate(row):
                _fill_cell(grid.cell(row_index, column_index), lines, theme, bold=False, fill="paper")
    return len(chunks)


def build_presentation(document: Document):
    presentation = Presentation()
    presentation.slide_width = emu(PAGE_W)
    presentation.slide_height = emu(PAGE_H)
    for page in document.pages:
        add_page(presentation, page, document)
    words = TEXT[document.language]
    table_slides = sum(add_table_slides(presentation, table, document, words) for table in document.tables)
    return presentation, table_slides


def main() -> int:
    tolerant_output()
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("map", help="code map JSON file")
    parser.add_argument("--out", required=True, help="path of the output PPTX file")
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
    presentation, table_slides = build_presentation(document)
    presentation.save(str(prepare_output(args.out)))
    state = "final" if document.verified else f"draft ({len(report.errors)} verification errors)"
    print(f"Rendered: {args.out} ({len(document.pages)} diagram pages, {table_slides} code reference table pages, {state})")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
