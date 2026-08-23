"""
reportforge.spec
================
Modele de donnees declaratif d'un rapport.

L'utilisateur de la librairie ne construit JAMAIS de HTML, de template,
ni de code de mise en page : il decrit ce qu'il veut (une Theme, une
GridConfig, une liste de Blocks) avec de simples objets Python, et le
moteur (engine.py + render_*.py) se charge de tout le rendu.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Literal, Optional, Union

Align = Literal["left", "center", "right", "justify"]
ChartType = Literal["bar", "barh", "line", "pie", "scatter", "area"]
AggFunc = Literal["sum", "mean", "min", "max", "count", "median"]


# --------------------------------------------------------------------------- #
# Theme : tout ce qui concerne l'apparence globale (couleurs, polices, etc.)
# --------------------------------------------------------------------------- #
@dataclass
class Theme:
    # Couleurs (hex "#RRGGBB")
    primary: str = "#1F3A5F"
    secondary: str = "#4C7EA8"
    accent: str = "#E8813C"
    background: str = "#FFFFFF"
    surface: str = "#F5F7FA"
    text: str = "#1A1A1A"
    text_muted: str = "#6B7280"
    border: str = "#D9DEE4"
    success: str = "#2E9E5B"
    danger: str = "#C0392B"

    table_header_bg: str = "#1F3A5F"
    table_header_text: str = "#FFFFFF"
    table_row_alt_bg: str = "#F0F3F7"

    # Typographie
    font_family: str = "Helvetica"       # nom logique ; mappe vers une police PDF/HTML
    base_font_size: int = 10             # pt
    title_font_size: int = 22
    heading_font_size: int = 14
    small_font_size: int = 8

    # Mise en page
    page_size: Literal["A4", "Letter"] = "A4"
    margin_mm: float = 16.0
    block_padding_mm: float = 3.5
    radius_mm: float = 1.5               # arrondi des cadres (HTML uniquement)

    def font_map(self) -> dict:
        """Associe le nom logique de police aux polices reportlab/HTML disponibles."""
        table = {
            "Helvetica": {"pdf": "Helvetica", "pdf_bold": "Helvetica-Bold",
                          "css": "Helvetica, Arial, sans-serif"},
            "Times": {"pdf": "Times-Roman", "pdf_bold": "Times-Bold",
                      "css": "'Times New Roman', Times, serif"},
            "Courier": {"pdf": "Courier", "pdf_bold": "Courier-Bold",
                        "css": "'Courier New', Courier, monospace"},
        }
        return table.get(self.font_family, table["Helvetica"])


# --------------------------------------------------------------------------- #
# Grille : nombre de colonnes configurable, espacement
# --------------------------------------------------------------------------- #
@dataclass
class GridConfig:
    columns: int = 12          # nombre de colonnes de la grille (ex: 12, 6, 4...)
    row_gap_mm: float = 4.0
    col_gap_mm: float = 4.0


# --------------------------------------------------------------------------- #
# Style local a un bloc (surcharge ponctuelle du theme)
# --------------------------------------------------------------------------- #
@dataclass
class BlockStyle:
    background: Optional[str] = None
    text_color: Optional[str] = None
    align: Align = "left"
    font_size: Optional[int] = None
    bold: bool = False
    border: bool = True
    padding_mm: Optional[float] = None


# --------------------------------------------------------------------------- #
# Blocs de contenu
# --------------------------------------------------------------------------- #
@dataclass
class Block:
    col_span: int = 12
    style: BlockStyle = field(default_factory=BlockStyle)
    title: Optional[str] = None


@dataclass
class TextBlock(Block):
    content: str = ""
    level: Literal["title", "heading", "paragraph", "caption"] = "paragraph"


@dataclass
class TableBlock(Block):
    headers: list[str] = field(default_factory=list)
    rows: list[list[Any]] = field(default_factory=list)
    col_widths_ratio: Optional[list[float]] = None   # proportions, somme = 1
    col_align: Optional[list[Align]] = None
    zebra: bool = True
    number_format: Optional[dict[int, str]] = None   # {index_colonne: "{:,.2f}"}


@dataclass
class StatBlock(Block):
    label: str = ""
    value: Union[str, int, float] = 0
    unit: str = ""
    delta: Optional[float] = None          # variation en % (positif/negatif)
    value_format: str = "{:,.0f}"


@dataclass
class CalcBlock(Block):
    """Statistique calculee dynamiquement a partir de donnees brutes."""
    label: str = ""
    data: list[Union[int, float]] = field(default_factory=list)
    agg: AggFunc = "sum"
    unit: str = ""
    value_format: str = "{:,.2f}"
    transform: Optional[Callable[[float], float]] = None  # ex: lambda x: x * 1.18


@dataclass
class ChartBlock(Block):
    chart_type: ChartType = "bar"
    categories: list[str] = field(default_factory=list)
    series: dict[str, list[float]] = field(default_factory=dict)  # {"Serie A": [..]}
    colors: Optional[list[str]] = None
    show_legend: bool = True
    show_values: bool = False
    height_mm: float = 70.0


@dataclass
class SpacerBlock(Block):
    height_mm: float = 6.0


# --------------------------------------------------------------------------- #
# Rapport complet
# --------------------------------------------------------------------------- #
@dataclass
class ReportSpec:
    title: str
    subtitle: str = ""
    author: str = ""
    theme: Theme = field(default_factory=Theme)
    grid: GridConfig = field(default_factory=GridConfig)
    blocks: list[Block] = field(default_factory=list)

    def add(self, block: Block) -> "ReportSpec":
        self.blocks.append(block)
        return self
