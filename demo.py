import sys
sys.path.insert(0, "/home/claude/reportforge")

from reportforge import (
    ReportSpec, Theme, GridConfig, BlockStyle,
    TextBlock, TableBlock, StatBlock, CalcBlock, ChartBlock, SpacerBlock, Report,
)

theme = Theme(
    primary="#0F3D3E", secondary="#2E8B7A", accent="#E0A458",
    background="#FFFFFF", surface="#F2F7F6", text="#1B1B1B",
    table_header_bg="#0F3D3E", font_family="Helvetica",
)

grid = GridConfig(columns=12, col_gap_mm=4, row_gap_mm=5)

spec = ReportSpec(
    title="Rapport de performance commerciale — T3 2026",
    subtitle="Direction des ventes Afrique de l'Est",
    author="Genere automatiquement",
    theme=theme,
    grid=grid,
)

spec.add(TextBlock(
    col_span=12, level="heading", content="Synthese executive",
))
spec.add(TextBlock(
    col_span=12, level="paragraph",
    content="Le chiffre d'affaires du troisieme trimestre progresse de **12%** par rapport "
            "au trimestre precedent, porte par la region *Bujumbura* et par le lancement "
            "de la nouvelle gamme premium.",
))

spec.add(StatBlock(col_span=3, label="Chiffre d'affaires", value=284500000, unit="BIF",
                    delta=12.4, value_format="{:,.0f}"))
spec.add(StatBlock(col_span=3, label="Nouveaux clients", value=138, delta=6.1))
spec.add(CalcBlock(col_span=3, label="Panier moyen", data=[45000, 62000, 51000, 73000, 39000],
                    agg="mean", unit="BIF", value_format="{:,.0f}"))
spec.add(StatBlock(col_span=3, label="Taux de retour", value=2.1, unit="%", delta=-0.4,
                    value_format="{:,.1f}"))

spec.add(ChartBlock(
    col_span=7, title="Evolution mensuelle du CA", chart_type="line",
    categories=["Juil", "Aout", "Sept"],
    series={"CA (millions BIF)": [92, 96.5, 96], "Objectif": [90, 93, 95]},
    show_legend=True,
))
spec.add(ChartBlock(
    col_span=5, title="Repartition par region", chart_type="pie",
    categories=["Bujumbura", "Gitega", "Ngozi", "Autres"],
    series={"part": [48, 22, 18, 12]}, show_values=True, show_legend=False,
))

spec.add(TableBlock(
    col_span=12, title="Detail des ventes par produit",
    headers=["Produit", "Unites vendues", "CA (BIF)", "Marge (%)"],
    rows=[
        ["Gamme Essentiel", 1240, 42500000, 18.5],
        ["Gamme Confort", 860, 71300000, 24.2],
        ["Gamme Premium", 310, 98900000, 31.7],
        ["Accessoires", 2100, 15600000, 40.1],
    ],
    col_align=["left", "right", "right", "right"],
    number_format={1: "{:,.0f}", 2: "{:,.0f}", 3: "{:,.1f}"},
    zebra=True,
))

spec.add(SpacerBlock(col_span=12, height_mm=3))
spec.add(TextBlock(
    col_span=12, level="caption",
    content="Source : systeme de facturation interne. Donnees arretees au 31/09/2026.",
    style=BlockStyle(align="left"),
))

report = Report(spec)
results = report.export_all("/home/claude/reportforge/out/rapport_T3")
for fmt, path in results.items():
    print(fmt, "->", path)
