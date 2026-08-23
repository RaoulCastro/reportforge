"""
reportforge.render_xlsx
========================
Rendu Excel natif. Les TableBlock deviennent de vrais tableaux de
cellules (exploitables, tri/formules possibles cote utilisateur), les
autres blocs (texte, stats, calculs) sont rendus via des cellules
fusionnees stylees, et les graphiques sont inseres comme images
ancrees (memes images matplotlib que les autres formats, pour un rendu
visuel identique). La grille (colonnes configurables) est simulee par
un decoupage en colonnes de feuille.
"""

from __future__ import annotations
from io import BytesIO
import datetime as _dt

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.drawing.image import Image as XLImage

from .spec import (
    ReportSpec, Block, TextBlock, TableBlock, StatBlock, CalcBlock, ChartBlock,
    SpacerBlock, Theme,
)
from .layout import pack_rows
from .charts import render_chart_png

_ALIGN = {"left": "left", "center": "center", "right": "right", "justify": "justify"}
from .aggregate import apply_agg
EXCEL_COLS_PER_GRID_COL = 2   # granularite : chaque colonne de grille = 2 colonnes Excel


def _hex(c: str) -> str:
    return c.lstrip("#").upper()


def _fill(color: str) -> PatternFill:
    h = _hex(color)
    return PatternFill(start_color=h, end_color=h, fill_type="solid")


def _thin_border(color: str) -> Border:
    side = Side(style="thin", color=_hex(color))
    return Border(top=side, bottom=side, left=side, right=side)


def _write_block(ws, b: Block, theme: Theme, row0: int, col0: int, col_span_excel: int):
    col1 = col0 + col_span_excel - 1

    if isinstance(b, SpacerBlock):
        return row0 + 1

    r = row0
    if b.title and not isinstance(b, TextBlock):
        cell = ws.cell(row=r, column=col0, value=b.title)
        ws.merge_cells(start_row=r, start_column=col0, end_row=r, end_column=col1)
        cell.font = Font(name="Calibri", size=theme.heading_font_size, bold=True, color=_hex(theme.primary))
        r += 1

    if isinstance(b, TextBlock):
        size_map = {"title": theme.title_font_size, "heading": theme.heading_font_size,
                    "paragraph": theme.base_font_size, "caption": theme.small_font_size}
        bold_default = b.level in ("title", "heading")
        color = b.style.text_color or (theme.primary if bold_default else theme.text)
        cell = ws.cell(row=r, column=col0, value=b.content)
        ws.merge_cells(start_row=r, start_column=col0, end_row=r, end_column=col1)
        cell.font = Font(name="Calibri", size=b.style.font_size or size_map[b.level],
                          bold=b.style.bold or bold_default, color=_hex(color))
        cell.alignment = Alignment(horizontal=_ALIGN[b.style.align], wrap_text=True, vertical="top")
        ws.row_dimensions[r].height = 20
        return r + 1

    if isinstance(b, TableBlock):
        header_fill = _fill(theme.table_header_bg)
        header_font = Font(name="Calibri", bold=True, color=_hex(theme.table_header_text))
        border = _thin_border(theme.border)
        fmt = b.number_format or {}
        n_cols = len(b.headers)
        span_per_col = max(1, col_span_excel // max(1, n_cols))

        for j, h in enumerate(b.headers):
            c0 = col0 + j * span_per_col
            c1 = min(c0 + span_per_col - 1, col1)
            cell = ws.cell(row=r, column=c0, value=h)
            if c1 > c0:
                ws.merge_cells(start_row=r, start_column=c0, end_row=r, end_column=c1)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center")
            cell.border = border
        r += 1
        for ridx, row in enumerate(b.rows):
            for j, v in enumerate(row):
                c0 = col0 + j * span_per_col
                is_number = isinstance(v, (int, float))
                cell = ws.cell(row=r, column=c0, value=v)
                cell.border = border
                if j in fmt and is_number:
                    cell.number_format = fmt[j].replace("{:,.0f}", "#,##0").replace("{:,.2f}", "#,##0.00")
                cell.alignment = Alignment(horizontal="right" if is_number else "left")
                if b.zebra and ridx % 2 == 1:
                    cell.fill = _fill(theme.table_row_alt_bg)
            r += 1
        return r + 1

    if isinstance(b, (StatBlock, CalcBlock)):
        if isinstance(b, StatBlock):
            label, value, unit, delta = b.label, b.value, b.unit, b.delta
        else:
            value = apply_agg(b.agg, b.data)
            if b.transform:
                value = b.transform(value)
            label, unit, delta = b.label, b.unit, None

        lc = ws.cell(row=r, column=col0, value=label.upper())
        ws.merge_cells(start_row=r, start_column=col0, end_row=r, end_column=col1)
        lc.font = Font(name="Calibri", size=theme.small_font_size, bold=True, color=_hex(theme.text_muted))
        r += 1
        vc = ws.cell(row=r, column=col0, value=value)
        ws.merge_cells(start_row=r, start_column=col0, end_row=r, end_column=col1)
        vc.font = Font(name="Calibri", size=theme.title_font_size, bold=True, color=_hex(theme.primary))
        if unit:
            vc.value = f"{value} {unit}"
        r += 1
        if delta is not None:
            dc = ws.cell(row=r, column=col0, value=f"{'▲' if delta >= 0 else '▼'} {abs(delta):.1f}%")
            ws.merge_cells(start_row=r, start_column=col0, end_row=r, end_column=col1)
            dc.font = Font(name="Calibri", size=theme.small_font_size, bold=True,
                            color=_hex(theme.success if delta >= 0 else theme.danger))
            r += 1
        return r + 1

    if isinstance(b, ChartBlock):
        width_in = (col_span_excel * 0.9)
        png = render_chart_png(b, theme, width_in)
        img = XLImage(BytesIO(png))
        img.width = int(width_in * 96)
        img.height = int(b.height_mm / 25.4 * 96)
        anchor = f"{get_column_letter(col0)}{r}"
        ws.add_image(img, anchor)
        rows_used = max(1, int(img.height / 15))
        return r + rows_used + 1

    return r + 1


def render_xlsx(spec: ReportSpec, output_path: str) -> str:
    theme = spec.theme
    grid = spec.grid
    wb = Workbook()
    ws = wb.active
    ws.title = spec.title[:31] if spec.title else "Rapport"

    total_excel_cols = grid.columns * EXCEL_COLS_PER_GRID_COL
    for c in range(1, total_excel_cols + 1):
        ws.column_dimensions[get_column_letter(c)].width = 10

    row = 1
    ws.cell(row=row, column=1, value=spec.title).font = Font(
        name="Calibri", size=theme.title_font_size, bold=True, color=_hex(theme.primary))
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=total_excel_cols)
    row += 1
    if spec.subtitle:
        ws.cell(row=row, column=1, value=spec.subtitle).font = Font(
            name="Calibri", size=theme.heading_font_size, color=_hex(theme.text_muted))
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=total_excel_cols)
        row += 1
    date_str = _dt.date.today().strftime("%d/%m/%Y")
    meta = f"{spec.author + '  •  ' if spec.author else ''}{date_str}"
    ws.cell(row=row, column=1, value=meta).font = Font(
        name="Calibri", size=theme.small_font_size, color=_hex(theme.text_muted))
    row += 2

    for row_blocks in pack_rows(spec.blocks, grid):
        col_cursor = 1
        max_next_row = row
        for b in row_blocks:
            span = max(1, min(b.col_span, grid.columns))
            col_span_excel = span * EXCEL_COLS_PER_GRID_COL
            next_row = _write_block(ws, b, theme, row, col_cursor, col_span_excel)
            max_next_row = max(max_next_row, next_row)
            col_cursor += col_span_excel
        row = max_next_row + 1

    ws.sheet_view.showGridLines = False
    wb.save(output_path)
    return output_path
