"""
reportforge.render_html
========================
Genere un fichier HTML autonome (CSS inline genere dynamiquement,
graphiques encodes en base64). Personne n'a besoin d'ecrire une seule
ligne de HTML : tout est produit programmatiquement a partir de la
ReportSpec, avec la meme grille (layout.pack_rows) que le moteur PDF.
"""

from __future__ import annotations
import base64
import datetime as _dt
import html as _html

from .spec import (
    ReportSpec, Block, TextBlock, TableBlock, StatBlock, CalcBlock, ChartBlock,
    SpacerBlock, Theme,
)
from .layout import pack_rows
from .charts import render_chart_png

from .aggregate import apply_agg


def _esc(s) -> str:
    return _html.escape(str(s))


def _css_var_theme(theme: Theme) -> str:
    fonts = theme.font_map()["css"]
    return f"""
:root {{
  --primary:{theme.primary}; --secondary:{theme.secondary}; --accent:{theme.accent};
  --background:{theme.background}; --surface:{theme.surface}; --text:{theme.text};
  --text-muted:{theme.text_muted}; --border:{theme.border};
  --success:{theme.success}; --danger:{theme.danger};
  --header-bg:{theme.table_header_bg}; --header-text:{theme.table_header_text};
  --row-alt:{theme.table_row_alt_bg};
  --font:{fonts}; --base:{theme.base_font_size}pt; --title:{theme.title_font_size}pt;
  --heading:{theme.heading_font_size}pt; --small:{theme.small_font_size}pt;
  --radius:{theme.radius_mm}mm; --pad:{theme.block_padding_mm}mm;
}}
* {{ box-sizing:border-box; }}
body {{ font-family:var(--font); color:var(--text); background:var(--background);
        margin:0; padding:{theme.margin_mm}mm; font-size:var(--base); }}
h1.report-title {{ color:var(--primary); font-size:var(--title); margin:0 0 2mm 0; }}
p.report-subtitle {{ color:var(--text-muted); font-size:var(--heading); margin:0 0 1mm 0; font-weight:normal; }}
p.report-meta {{ color:var(--text-muted); font-size:var(--small); margin:0 0 6mm 0; }}
.grid-row {{ display:grid; grid-template-columns: repeat({{cols}}, 1fr); gap:{{row_gap}}mm {{col_gap}}mm;
             margin-bottom:{{row_gap}}mm; align-items:stretch; }}
.block {{ background:var(--surface); border:0.4pt solid var(--border); border-radius:var(--radius);
          padding:var(--pad); overflow:hidden; }}
.block.no-border {{ border:none; }}
.block h3 {{ font-size:var(--heading); color:var(--primary); margin:0 0 2mm 0; }}
table.rf-table {{ width:100%; border-collapse:collapse; font-size:var(--base); }}
table.rf-table thead th {{ background:var(--header-bg); color:var(--header-text);
                           padding:2mm 2.5mm; text-align:center; border-bottom:1pt solid var(--primary); }}
table.rf-table tbody td {{ padding:1.8mm 2.5mm; border-bottom:0.3pt solid var(--border); }}
table.rf-table tbody tr:nth-child(even) {{ background:var(--row-alt); }}
.stat-label {{ font-size:var(--small); color:var(--text-muted); letter-spacing:.04em;
               text-transform:uppercase; margin:0 0 1mm 0; }}
.stat-value {{ font-size:var(--title); color:var(--primary); font-weight:bold; margin:0; }}
.stat-delta {{ font-size:var(--small); font-weight:bold; margin-top:1mm; }}
.stat-delta.up {{ color:var(--success); }} .stat-delta.down {{ color:var(--danger); }}
.chart-img {{ width:100%; height:auto; display:block; }}
footer.report-footer {{ margin-top:8mm; padding-top:2mm; border-top:0.4pt solid var(--border);
                        font-size:var(--small); color:var(--text-muted);
                        display:flex; justify-content:space-between; }}
@media print {{ body {{ padding:0; }} .block {{ break-inside:avoid; }} }}
"""


def _align_css(a: str) -> str:
    return {"left": "left", "center": "center", "right": "right", "justify": "justify"}[a]


def _render_text(b: TextBlock, theme: Theme) -> str:
    import re
    content = _esc(b.content)
    content = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", content)
    content = re.sub(r"(?<!\*)\*(?!\*)(.+?)\*(?!\*)", r"<i>\1</i>", content)
    content = content.replace("\n", "<br/>")
    tag = {"title": "h1", "heading": "h2", "paragraph": "p", "caption": "small"}[b.level]
    color = f"color:{b.style.text_color};" if b.style.text_color else ""
    size = f"font-size:{b.style.font_size}pt;" if b.style.font_size else ""
    weight = "font-weight:bold;" if (b.style.bold or b.level in ("title", "heading")) else ""
    return f'<{tag} style="text-align:{_align_css(b.style.align)};{color}{size}{weight}margin:0;">{content}</{tag}>'


def _render_table(b: TableBlock) -> str:
    fmt = b.number_format or {}
    aligns = b.col_align or ["left"] * len(b.headers)
    thead = "".join(f"<th>{_esc(h)}</th>" for h in b.headers)
    body_rows = []
    for row in b.rows:
        cells = []
        for i, v in enumerate(row):
            val = fmt[i].format(v) if (i in fmt and isinstance(v, (int, float))) else v
            cells.append(f'<td style="text-align:{_align_css(aligns[i] if i < len(aligns) else "left")};">{_esc(val)}</td>')
        body_rows.append("<tr>" + "".join(cells) + "</tr>")
    zebra_class = "" if b.zebra else ' style="--row-alt:transparent;"'
    return f'<table class="rf-table"{zebra_class}><thead><tr>{thead}</tr></thead><tbody>{"".join(body_rows)}</tbody></table>'


def _stat_html(label: str, value_str: str, unit: str, delta) -> str:
    delta_html = ""
    if delta is not None:
        cls = "up" if delta >= 0 else "down"
        arrow = "&#9650;" if delta >= 0 else "&#9660;"
        delta_html = f'<div class="stat-delta {cls}">{arrow} {abs(delta):.1f}%</div>'
    unit_html = f" {_esc(unit)}" if unit else ""
    return (f'<div class="stat-label">{_esc(label)}</div>'
            f'<div class="stat-value">{_esc(value_str)}{unit_html}</div>{delta_html}')


def _render_stat(b: StatBlock) -> str:
    return _stat_html(b.label, b.value_format.format(b.value), b.unit, b.delta)


def _render_calc(b: CalcBlock) -> str:
    value = apply_agg(b.agg, b.data)
    if b.transform:
        value = b.transform(value)
    return _stat_html(b.label, b.value_format.format(value), b.unit, None)


def _render_chart(b: ChartBlock, theme: Theme) -> str:
    width_in = 6.0
    png = render_chart_png(b, theme, width_in)
    b64 = base64.b64encode(png).decode("ascii")
    return f'<img class="chart-img" src="data:image/png;base64,{b64}" alt="{_esc(b.title or "graphique")}"/>'


def _block_html(b: Block, theme: Theme) -> str:
    if isinstance(b, SpacerBlock):
        return f'<div style="height:{b.height_mm}mm;"></div>'

    if isinstance(b, TextBlock):
        inner = _render_text(b, theme)
        border_cls = "" if b.style.border else " no-border"
        bg = f"background:{b.style.background};" if b.style.background else ""
        return f'<div class="block{border_cls}" style="{bg}">{inner}</div>'

    if isinstance(b, TableBlock):
        inner = _render_table(b)
    elif isinstance(b, StatBlock):
        inner = _render_stat(b)
    elif isinstance(b, CalcBlock):
        inner = _render_calc(b)
    elif isinstance(b, ChartBlock):
        inner = _render_chart(b, theme)
    else:
        inner = ""

    title_html = f"<h3>{_esc(b.title)}</h3>" if b.title else ""
    border_cls = "" if b.style.border else " no-border"
    bg = f"background:{b.style.background};" if b.style.background else ""
    align = f"text-align:{_align_css(b.style.align)};" if isinstance(b, (StatBlock, CalcBlock)) else ""
    return f'<div class="block{border_cls}" style="{bg}{align}">{title_html}{inner}</div>'


def render_html(spec: ReportSpec, output_path: str) -> str:
    theme = spec.theme
    grid = spec.grid
    css = _css_var_theme(theme).replace("{cols}", str(grid.columns)) \
        .replace("{row_gap}", str(grid.row_gap_mm)).replace("{col_gap}", str(grid.col_gap_mm))

    rows_html = []
    for row_blocks in pack_rows(spec.blocks, grid):
        cells = []
        for b in row_blocks:
            span = max(1, min(b.col_span, grid.columns))
            cells.append(f'<div style="grid-column: span {span};">{_block_html(b, theme)}</div>')
        rows_html.append(f'<div class="grid-row">{"".join(cells)}</div>')

    date_str = _dt.date.today().strftime("%d/%m/%Y")
    meta = f"{_esc(spec.author)} &bull; {date_str}" if spec.author else date_str

    doc = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8"/>
<title>{_esc(spec.title)}</title>
<style>{css}</style>
</head>
<body>
<h1 class="report-title">{_esc(spec.title)}</h1>
{f'<p class="report-subtitle">{_esc(spec.subtitle)}</p>' if spec.subtitle else ""}
<p class="report-meta">{meta}</p>
{"".join(rows_html)}
<footer class="report-footer"><span>{_esc(spec.title)}</span><span>reportforge</span></footer>
</body>
</html>"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(doc)
    return output_path
