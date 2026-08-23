"""
reportforge.aggregate
======================
Fonctions d'agregation partagees (utilisees par CalcBlock dans les 4
moteurs de rendu, et par les connecteurs pour les group-by).
"""

from __future__ import annotations

AGG_FUNCS = {
    "sum": lambda d: sum(d),
    "mean": lambda d: sum(d) / len(d) if d else 0,
    "median": lambda d: sorted(d)[len(d) // 2] if d else 0,
    "min": lambda d: min(d) if d else 0,
    "max": lambda d: max(d) if d else 0,
    "count": lambda d: len(d),
}


def apply_agg(name: str, data: list) -> float:
    if name not in AGG_FUNCS:
        raise ValueError(f"Agregation '{name}' inconnue. Disponibles : {sorted(AGG_FUNCS)}")
    return AGG_FUNCS[name](data)
