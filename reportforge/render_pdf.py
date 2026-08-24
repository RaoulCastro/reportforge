"""
reportforge.render_pdf
=======================
Moteur de rendu PDF, base sur reportlab (moteur PDF professionnel,
controle au point pres des couleurs, polices, alignements, bordures).
"""

from __future__ import annotations
import datetime as _dt
import re
import xml.sax.saxutils as _saxutils

from reportlab.lib.pagesizes import A4, LETTER
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, Flowable, KeepTogether
)

from .spec import (
    ReportSpec, Block, TextBlock, TableBlock, StatBlock, CalcBlock, ChartBlock,
    SpacerBlock, Theme, GridConfig, Align,
)
from .layout import pack_rows
from .charts import render_chart_png

_ALIGN_MAP = {"left": TA_LEFT, "center": TA_CENTER, "right": TA_RIGHT, "justify": TA_JUSTIFY}


def _hx(color: str):
    return HexColor(color)


def _esc_xml(text) -> str:
    """Echappe &, < et > avant de les injecter dans le mini-XML de reportlab
    (Paragraph). Sans cela, une valeur contenant par ex. '&' casse le rendu
    ou produit un texte tronque/deforme."""
    return _saxutils.escape(str(text))


def _md_inline(text: str) -> str:
    """Convertit un sous-ensemble markdown (**gras**, *italique*) en balises reportlab.
    Le texte source est d'abord echappe (voir _esc_xml) puis les balises de mise
    en forme sont injectees : l'ordre est important, sinon un '&' ou '<' dans le
    texte utilisateur casserait le parseur XML interne de Paragraph."""
    text = _esc_xml(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*(?!\*)(.+?)\*(?!\*)", r"<i>\1</i>", text)
    return text.replace("\n", "<br/>")


class _Ctx:
    """Contexte partage pendant le rendu : theme, grille, largeurs calculees."""

    def __init__(self, theme: Theme, grid: GridConfig, usable_width: float):
        self.theme = theme
        self.grid = grid
        self.usable_width = usable_width
        fonts = theme.font_map()
        self.font = fonts["pdf"]
        self.font_bold = fonts["pdf_bold"]

    def col_width(self) -> float:
        gap = self.grid.col_gap_mm * mm
        return (self.usable_width - (self.grid.columns - 1) * gap) / self.grid.columns

    def span_width(self, span: int) -> float:
        gap = self.grid.col_gap_mm * mm
        cw = self.col_width()
        return span * cw + (span - 1) * gap


# --------------------------------------------------------------------------- #
# Rendu de chaque type de bloc -> liste de Flowables
# --------------------------------------------------------------------------- #
def _para_style(theme: Theme, ctx: _Ctx, size: int, bold: bool, color: str, align: Align):
    return ParagraphStyle(
        name="auto", fontName=ctx.font_bold if bold else ctx.font,
        fontSize=size, leading=size * 1.35, textColor=_hx(color),
        alignment=_ALIGN_MAP[align],
    )


def _render_text(block: TextBlock, ctx: _Ctx) -> list:
    theme = ctx.theme
    size_map = {
        "title": theme.title_font_size, "heading": theme.heading_font_size,
        "paragraph": theme.base_font_size, "caption": theme.small_font_size,
    }
    bold_default = block.level in ("title", "heading")
    size = block.style.font_size or size_map[block.level]
    color = block.style.text_color or (theme.primary if block.level in ("title", "heading") else theme.text)
    style = _para_style(theme, ctx, size, block.style.bold or bold_default, color, block.style.align)
    return [Paragraph(_md_inline(block.content), style)]


def _render_table(block: TableBlock, ctx: _Ctx, width: float) -> list:
    """Construit le tableau avec des cellules Paragraph (et non des chaines
    brutes). C'est le point cle : un Paragraph enveloppe (word-wrap) toujours
    son texte a l'interieur de la largeur de colonne allouee -- il ne peut
    jamais deborder visuellement sur la colonne voisine. Une chaine brute
    passee directement a Table, elle, est dessinee sur une seule ligne sans
    contrainte de largeur et peut chevaucher les colonnes suivantes des que
    le contenu est plus long que la colonne (c'etait le bug)."""
    theme = ctx.theme
    n_cols = len(block.headers)
    if block.col_widths_ratio:
        widths = [width * r for r in block.col_widths_ratio]
    else:
        widths = [width / n_cols] * n_cols

    fmt = block.number_format or {}
    aligns = block.col_align or ["left"] * n_cols
    base_size = block.style.font_size or theme.base_font_size

    header_style = _para_style(theme, ctx, base_size, True, theme.table_header_text, "center")
    header_row = [Paragraph(_esc_xml(h), header_style) for h in block.headers]

    body_rows = []
    for row in block.rows:
        cells = []
        for i, v in enumerate(row):
            if i in fmt and isinstance(v, (int, float)):
                text = fmt[i].format(v)
            else:
                text = str(v)
            align = aligns[i] if i < len(aligns) else "left"
            cell_style = _para_style(theme, ctx, base_size, False, theme.text, align)
            cells.append(Paragraph(_esc_xml(text), cell_style))
        body_rows.append(cells)

    data = [header_row] + body_rows
    t = Table(data, colWidths=widths, repeatRows=1)

    ts = [
        ("BACKGROUND", (0, 0), (-1, 0), _hx(theme.table_header_bg)),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("LINEBELOW", (0, 0), (-1, 0), 0.8, _hx(theme.primary)),
        ("LINEBELOW", (0, 1), (-1, -2), 0.3, _hx(theme.border)),
    ]
    if block.zebra:
        ts.append(("ROWBACKGROUNDS", (0, 1), (-1, -1), [_hx(theme.background), _hx(theme.table_row_alt_bg)]))
    t.setStyle(TableStyle(ts))
    return [t]


def _stat_flowable(label: str, value_str: str, unit: str, delta, ctx: _Ctx) -> list:
    theme = ctx.theme
    out = []
    out.append(Paragraph(label.upper(), _para_style(theme, ctx, theme.small_font_size, True,
                                                      theme.text_muted, "left")))
    val_line = f"{value_str}{(' ' + unit) if unit else ''}"
    out.append(Paragraph(val_line, _para_style(theme, ctx, theme.title_font_size, True,
                                                theme.primary, "left")))
    if delta is not None:
        color = theme.success if delta >= 0 else theme.danger
        arrow = "\u25B2" if delta >= 0 else "\u25BC"
        out.append(Paragraph(f"{arrow} {abs(delta):.1f}%",
                              _para_style(theme, ctx, theme.small_font_size, True, color, "left")))
    return out


def _render_stat(block: StatBlock, ctx: _Ctx) -> list:
    return _stat_flowable(block.label, block.value_format.format(block.value), block.unit, block.delta, ctx)


from .aggregate import apply_agg


def _render_calc(block: CalcBlock, ctx: _Ctx) -> list:
    value = apply_agg(block.agg, block.data)
    if block.transform:
        value = block.transform(value)
    return _stat_flowable(block.label, block.value_format.format(value), block.unit, None, ctx)


def _render_chart(block: ChartBlock, ctx: _Ctx, width: float) -> list:
    width_in = width / 72.0
    png = render_chart_png(block, ctx.theme, width_in)
    from io import BytesIO
    img = Image(BytesIO(png))
    img._restrictSize(width, block.height_mm * mm * 1.6)
    out = []
    out.append(img)
    return out


def _render_block_content(block: Block, ctx: _Ctx, width: float) -> list:
    if isinstance(block, TextBlock):
        content = _render_text(block, ctx)
    elif isinstance(block, TableBlock):
        content = _render_table(block, ctx, width - 2 * ctx.theme.block_padding_mm * mm)
    elif isinstance(block, StatBlock):
        content = _render_stat(block, ctx)
    elif isinstance(block, CalcBlock):
        content = _render_calc(block, ctx)
    elif isinstance(block, ChartBlock):
        content = _render_chart(block, ctx, width - 2 * ctx.theme.block_padding_mm * mm)
    elif isinstance(block, SpacerBlock):
        return [Spacer(1, block.height_mm * mm)]
    else:
        content = []

    if block.title and not isinstance(block, (TextBlock, SpacerBlock)):
        title_style = _para_style(ctx.theme, ctx, ctx.theme.heading_font_size, True, ctx.theme.primary, "left")
        content = [Paragraph(_esc_xml(block.title), title_style), Spacer(1, 2 * mm)] + content
    return content


def _wrap_container(content: list, block: Block, ctx: _Ctx, width: float):
    theme = ctx.theme
    style = block.style
    padding = (style.padding_mm if style.padding_mm is not None else theme.block_padding_mm) * mm
    bg = _hx(style.background or theme.surface) if not isinstance(block, SpacerBlock) else None

    if isinstance(block, SpacerBlock):
        return content[0]

    t = Table([[content]], colWidths=[width])
    ts = [
        ("LEFTPADDING", (0, 0), (-1, -1), padding),
        ("RIGHTPADDING", (0, 0), (-1, -1), padding),
        ("TOPPADDING", (0, 0), (-1, -1), padding),
        ("BOTTOMPADDING", (0, 0), (-1, -1), padding),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]
    if bg is not None:
        ts.append(("BACKGROUND", (0, 0), (-1, -1), bg))
    if style.border:
        ts.append(("BOX", (0, 0), (-1, -1), 0.6, _hx(theme.border)))
    t.setStyle(TableStyle(ts))
    return t


def _build_row(row_blocks: list[Block], ctx: _Ctx):
    cells, widths = [], []
    gap = ctx.grid.col_gap_mm * mm
    for i, b in enumerate(row_blocks):
        w = ctx.span_width(max(1, min(b.col_span, ctx.grid.columns)))
        content = _render_block_content(b, ctx, w)
        cells.append(_wrap_container(content, b, ctx, w))
        widths.append(w)
        if i < len(row_blocks) - 1:
            cells.append("")
            widths.append(gap)
    row_table = Table([cells], colWidths=widths)
    row_table.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return row_table


def render_pdf(spec: ReportSpec, output_path: str) -> str:
    theme = spec.theme
    page = A4 if theme.page_size == "A4" else LETTER
    margin = theme.margin_mm * mm
    doc = SimpleDocTemplate(
        output_path, pagesize=page,
        leftMargin=margin, rightMargin=margin, topMargin=margin, bottomMargin=margin,
        title=spec.title, author=spec.author or "reportforge",
    )
    usable_width = page[0] - 2 * margin
    ctx = _Ctx(theme, spec.grid, usable_width)

    story = []
    story.append(Paragraph(spec.title, _para_style(theme, ctx, theme.title_font_size, True, theme.primary, "left")))
    if spec.subtitle:
        story.append(Paragraph(spec.subtitle, _para_style(theme, ctx, theme.heading_font_size, False,
                                                            theme.text_muted, "left")))
    meta = spec.author or ""
    date_str = _dt.date.today().strftime("%d/%m/%Y")
    meta = f"{meta}  \u2022  {date_str}" if meta else date_str
    story.append(Paragraph(meta, _para_style(theme, ctx, theme.small_font_size, False, theme.text_muted, "left")))
    story.append(Spacer(1, 6 * mm))

    rows = pack_rows(spec.blocks, spec.grid)
    for row_blocks in rows:
        story.append(_build_row(row_blocks, ctx))
        story.append(Spacer(1, spec.grid.row_gap_mm * mm))

    def _footer(canvas, doc_):
        canvas.saveState()
        canvas.setFont(ctx.font, theme.small_font_size)
        canvas.setFillColor(_hx(theme.text_muted))
        canvas.drawString(margin, 10 * mm, spec.title)
        canvas.drawRightString(page[0] - margin, 10 * mm, f"Page {doc_.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return output_path