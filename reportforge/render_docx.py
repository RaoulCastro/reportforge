"""
reportforge.render_docx
========================
Rendu Word natif. Un document .docx n'a pas de moteur "CSS grid" : on
reconstruit la meme disposition en grille (layout.pack_rows) a l'aide
de tableaux Word invisibles (bordures neutralisees), avec fusion de
cellules pour respecter le col_span. Couleurs, tailles, gras et
alignement sont appliques via l'API python-docx + quelques extensions
OOXML directes (necessaires pour la couleur de fond de cellule, non
exposee nativement par python-docx).
"""

from __future__ import annotations
from io import BytesIO
import datetime as _dt

from docx import Document
from docx.shared import Pt, Mm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

from .spec import (
    ReportSpec, Block, TextBlock, TableBlock, StatBlock, CalcBlock, ChartBlock,
    SpacerBlock, Theme, Align,
)
from .layout import pack_rows
from .charts import render_chart_png

_ALIGN = {"left": WD_ALIGN_PARAGRAPH.LEFT, "center": WD_ALIGN_PARAGRAPH.CENTER,
          "right": WD_ALIGN_PARAGRAPH.RIGHT, "justify": WD_ALIGN_PARAGRAPH.JUSTIFY}

from .aggregate import apply_agg


def _rgb(hex_color: str) -> RGBColor:
    hex_color = hex_color.lstrip("#")
    return RGBColor(int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16))


def _shade_cell(cell, hex_color: str):
    hex_color = hex_color.lstrip("#")
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), hex_color)
    cell._tc.get_or_add_tcPr().append(shd)


def _no_border(table):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "none")
        el.set(qn("w:sz"), "0")
        borders.append(el)
    tbl_pr.append(borders)


def _cell_margins(cell, mm_val: float):
    tc_pr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    twips = int(mm_val * 56.7)
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:w"), str(twips))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tc_pr.append(mar)


def _write_run(paragraph, text: str, theme: Theme, size: int, bold: bool, color: str, italic=False):
    run = paragraph.add_run(text)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = _rgb(color)
    run.font.name = "Calibri"


def _fill_text_block(cell, b: TextBlock, theme: Theme):
    size_map = {"title": theme.title_font_size, "heading": theme.heading_font_size,
                "paragraph": theme.base_font_size, "caption": theme.small_font_size}
    bold_default = b.level in ("title", "heading")
    color = b.style.text_color or (theme.primary if bold_default else theme.text)
    p = cell.paragraphs[0]
    p.alignment = _ALIGN[b.style.align]
    for i, line in enumerate(b.content.split("\n")):
        if i > 0:
            p = cell.add_paragraph()
            p.alignment = _ALIGN[b.style.align]
        _write_run(p, line, theme, b.style.font_size or size_map[b.level], b.style.bold or bold_default, color)


def _fill_table_block(cell, b: TableBlock, theme: Theme):
    holder = cell.add_paragraph()  # place-holder pour garder l'ordre; retire ensuite
    n_rows = len(b.rows) + 1
    n_cols = len(b.headers)
    tbl = cell.add_table(rows=n_rows, cols=n_cols)
    tbl.alignment = WD_TABLE_ALIGNMENT.LEFT
    fmt = b.number_format or {}
    aligns = b.col_align or ["left"] * n_cols

    for j, h in enumerate(b.headers):
        c = tbl.cell(0, j)
        c.text = ""
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _write_run(p, str(h), theme, theme.base_font_size, True, theme.table_header_text)
        _shade_cell(c, theme.table_header_bg)

    for r, row in enumerate(b.rows, start=1):
        for j, v in enumerate(row):
            val = fmt[j].format(v) if (j in fmt and isinstance(v, (int, float))) else str(v)
            c = tbl.cell(r, j)
            c.text = ""
            p = c.paragraphs[0]
            p.alignment = _ALIGN.get(aligns[j] if j < len(aligns) else "left", WD_ALIGN_PARAGRAPH.LEFT)
            _write_run(p, val, theme, theme.base_font_size, False, theme.text)
            if b.zebra and r % 2 == 0:
                _shade_cell(c, theme.table_row_alt_bg)

    # supprime le paragraphe vide inutile laisse par add_paragraph
    holder._p.getparent().remove(holder._p)


def _fill_stat(cell, label, value_str, unit, delta, theme: Theme):
    # cell.paragraphs[-1] et non [0] : si un titre de bloc a deja ete ecrit,
    # il occupe le paragraphe 0 et un paragraphe vide a ete ajoute apres lui
    # (voir _fill_block) -- c'est CE paragraphe vide, le dernier de la liste,
    # qu'il faut remplir. Reutiliser [0] ecrivait le libelle par-dessus le
    # titre dans le meme paragraphe.
    p = cell.paragraphs[-1]
    _write_run(p, label.upper(), theme, theme.small_font_size, True, theme.text_muted)
    p2 = cell.add_paragraph()
    _write_run(p2, f"{value_str}{(' ' + unit) if unit else ''}", theme, theme.title_font_size, True, theme.primary)
    if delta is not None:
        p3 = cell.add_paragraph()
        color = theme.success if delta >= 0 else theme.danger
        arrow = "\u25B2" if delta >= 0 else "\u25BC"
        _write_run(p3, f"{arrow} {abs(delta):.1f}%", theme, theme.small_font_size, True, color)


def _fill_chart(cell, b: ChartBlock, theme: Theme, width_mm: float):
    png = render_chart_png(b, theme, width_mm / 25.4)
    # Meme correctif que _fill_stat : ecrire dans le dernier paragraphe
    # existant (celui laisse vide apres un eventuel titre), jamais dans
    # paragraphs[0] qui peut deja contenir le titre du bloc.
    p = cell.paragraphs[-1]
    run = p.add_run()
    # Largeur ET hauteur explicites : on ne laisse pas Word deduire la
    # hauteur du ratio largeur/hauteur reel du PNG. C'est une securite
    # supplementaire (le vrai correctif est dans charts.py, qui garantit
    # deja un PNG a la taille demandee) qui empeche toute deformation
    # meme si une image aux proportions inattendues venait a etre fournie.
    run.add_picture(BytesIO(png), width=Mm(width_mm), height=Mm(b.height_mm))


def _fill_block(cell, b: Block, theme: Theme, width_mm: float):
    _cell_margins(cell, theme.block_padding_mm)
    if b.style.background:
        _shade_cell(cell, b.style.background.lstrip("#"))
    elif not isinstance(b, (TextBlock, SpacerBlock)):
        _shade_cell(cell, theme.surface.lstrip("#"))

    if isinstance(b, SpacerBlock):
        return
    if b.title and not isinstance(b, TextBlock):
        p = cell.paragraphs[0]
        _write_run(p, b.title, theme, theme.heading_font_size, True, theme.primary)
        cell.add_paragraph()

    if isinstance(b, TextBlock):
        _fill_text_block(cell, b, theme)
    elif isinstance(b, TableBlock):
        _fill_table_block(cell, b, theme)
    elif isinstance(b, StatBlock):
        _fill_stat(cell, b.label, b.value_format.format(b.value), b.unit, b.delta, theme)
    elif isinstance(b, CalcBlock):
        value = apply_agg(b.agg, b.data)
        if b.transform:
            value = b.transform(value)
        _fill_stat(cell, b.label, b.value_format.format(value), b.unit, None, theme)
    elif isinstance(b, ChartBlock):
        _fill_chart(cell, b, theme, width_mm - 2 * theme.block_padding_mm)


def render_docx(spec: ReportSpec, output_path: str) -> str:
    theme = spec.theme
    grid = spec.grid
    doc = Document()
    section = doc.sections[0]
    section.left_margin = section.right_margin = Mm(theme.margin_mm)
    section.top_margin = section.bottom_margin = Mm(theme.margin_mm)
    page_width_mm = (210 if theme.page_size == "A4" else 216) - 2 * theme.margin_mm

    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(theme.base_font_size)

    h = doc.add_paragraph()
    _write_run(h, spec.title, theme, theme.title_font_size, True, theme.primary)
    if spec.subtitle:
        sp = doc.add_paragraph()
        _write_run(sp, spec.subtitle, theme, theme.heading_font_size, False, theme.text_muted)
    meta = doc.add_paragraph()
    date_str = _dt.date.today().strftime("%d/%m/%Y")
    _write_run(meta, f"{spec.author + '  •  ' if spec.author else ''}{date_str}",
               theme, theme.small_font_size, False, theme.text_muted)
    doc.add_paragraph()

    for row_blocks in pack_rows(spec.blocks, grid):
        total_span = sum(max(1, min(b.col_span, grid.columns)) for b in row_blocks)
        tbl = doc.add_table(rows=1, cols=len(row_blocks))
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        _no_border(tbl)
        for i, b in enumerate(row_blocks):
            span = max(1, min(b.col_span, grid.columns))
            width_mm = page_width_mm * span / grid.columns
            cell = tbl.rows[0].cells[i]
            cell.width = Mm(width_mm)
            _fill_block(cell, b, theme, width_mm)
        doc.add_paragraph()

    doc.save(output_path)
    return output_path