"""
reportforge.charts
===================
Rendu des ChartBlock en image PNG (via matplotlib, backend "Agg", sans
interface graphique). L'image produite est ensuite embarquee dans le
PDF, le HTML (en base64), le DOCX ou le XLSX : le rendu visuel est donc
identique quel que soit le format d'export final.
"""

from __future__ import annotations
import io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

from .spec import ChartBlock, Theme

DEFAULT_PALETTE = ["#1F3A5F", "#E8813C", "#4C7EA8", "#2E9E5B", "#C0392B", "#8E44AD", "#F1C40F"]


def render_chart_png(block: ChartBlock, theme: Theme, width_in: float) -> bytes:
    colors = block.colors or DEFAULT_PALETTE
    height_in = block.height_mm / 25.4
    fig, ax = plt.subplots(figsize=(width_in, height_in), dpi=200)
    fig.patch.set_alpha(0)
    ax.set_facecolor("none")

    series_names = list(block.series.keys())
    n_cat = len(block.categories)

    if block.chart_type in ("bar", "barh"):
        n_series = max(1, len(series_names))
        bar_w = 0.8 / n_series
        for i, name in enumerate(series_names):
            values = block.series[name]
            positions = [x + i * bar_w for x in range(n_cat)]
            if block.chart_type == "bar":
                bars = ax.bar(positions, values, width=bar_w, label=name,
                               color=colors[i % len(colors)])
                if block.show_values:
                    ax.bar_label(bars, fmt="%.0f", fontsize=7, padding=2)
            else:
                bars = ax.barh(positions, values, height=bar_w, label=name,
                                color=colors[i % len(colors)])
        tick_pos = [x + bar_w * (n_series - 1) / 2 for x in range(n_cat)]
        if block.chart_type == "bar":
            ax.set_xticks(tick_pos, block.categories, fontsize=8, rotation=0)
        else:
            ax.set_yticks(tick_pos, block.categories, fontsize=8)

    elif block.chart_type in ("line", "area"):
        x = range(n_cat)
        for i, name in enumerate(series_names):
            values = block.series[name]
            ax.plot(x, values, label=name, color=colors[i % len(colors)],
                     marker="o", markersize=3, linewidth=1.8)
            if block.chart_type == "area":
                ax.fill_between(x, values, alpha=0.18, color=colors[i % len(colors)])
        ax.set_xticks(list(x), block.categories, fontsize=8, rotation=0)

    elif block.chart_type == "scatter":
        for i, name in enumerate(series_names):
            values = block.series[name]
            x = range(len(values))
            ax.scatter(list(x), values, label=name, color=colors[i % len(colors)], s=18)

    elif block.chart_type == "pie":
        name = series_names[0] if series_names else ""
        values = block.series.get(name, [])
        ax.pie(values, labels=block.categories, colors=colors[:len(values)],
               autopct="%1.0f%%" if block.show_values else None,
               textprops={"fontsize": 8}, radius=0.82, labeldistance=1.08)
        # Marge fixe autour du disque pour que les libelles externes restent
        # dans le cadre de la figure SANS recourir a un recadrage automatique
        # (voir la note sur bbox_inches plus bas : un recadrage dynamique
        # rendrait la taille finale de l'image imprevisible).
        ax.set_xlim(-1.4, 1.4)
        ax.set_ylim(-1.35, 1.35)
        ax.axis("equal")

    if block.chart_type != "pie":
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color(theme.border)
        ax.spines["bottom"].set_color(theme.border)
        ax.tick_params(colors=theme.text_muted, labelsize=8)
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
        ax.grid(axis="y", color=theme.border, linewidth=0.6, alpha=0.6)
        ax.set_axisbelow(True)

    if block.show_legend and len(series_names) > 1:
        ax.legend(fontsize=7, frameon=False, loc="upper center",
                   bbox_to_anchor=(0.5, -0.12), ncol=min(4, len(series_names)))

    # Le titre du bloc est deja affiche par le conteneur (carte) dans les 4
    # moteurs de rendu ; on evite de le dupliquer a l'interieur de l'image.

    fig.tight_layout()
    buf = io.BytesIO()
    # IMPORTANT : pas de bbox_inches="tight" ici. Ce reglage recadre l'image
    # sur le contenu reellement dessine (utile pour un camembert dont les
    # etiquettes debordent), MAIS il rend la taille finale du PNG imprevisible
    # et disproportionnee des que les libelles sont longs (un camembert peut
    # se retrouver tres large et tres bas). Comme le DOCX/PPTX/XLSX deduisent
    # ensuite la hauteur d'affichage a partir du ratio largeur/hauteur reel du
    # PNG, un tel recadrage provoquait un graphique quasi invisible ("ecrase")
    # une fois insere dans Word. fig.tight_layout() suffit a eviter que les
    # elements se chevauchent, tout en conservant exactement la taille
    # (width_in x height_in) demandee par l'appelant.
    fig.savefig(buf, format="png", transparent=True)
    plt.close(fig)
    buf.seek(0)
    return buf.read()