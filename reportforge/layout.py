"""
reportforge.layout
===================
Algorithme de "bin packing" en grille (comme CSS grid auto-flow: row).

Les blocs sont places de gauche a droite ; des qu'un bloc ne rentre plus
dans la largeur restante de la ligne courante, on passe a la ligne
suivante. Utilise a la fois par le rendu PDF et par le rendu HTML pour
garantir un rendu identique quel que soit le format de sortie.
"""

from __future__ import annotations
from .spec import Block, GridConfig


def pack_rows(blocks: list[Block], grid: GridConfig) -> list[list[Block]]:
    rows: list[list[Block]] = []
    current: list[Block] = []
    used = 0

    for b in blocks:
        b.col_span = max(1, min(b.col_span, grid.columns))
        span = b.col_span
        if used + span > grid.columns:
            if current:
                rows.append(current)
            current = [b]
            used = span
        else:
            current.append(b)
            used += span

    if current:
        rows.append(current)
    return rows
