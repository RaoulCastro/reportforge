"""
reportforge.connectors.base
============================
Toute source de donnees (CSV, SQL, API) converge vers la meme
representation intermediaire : une liste de dict (`records`). Le
RecordSet ci-dessous porte la logique UNIQUE de transformation vers
les blocs du rapport (TableBlock, ChartBlock, StatBlock, CalcBlock),
partagee par les 3 connecteurs : on ne l'ecrit qu'une fois.
"""

from __future__ import annotations
from collections import OrderedDict
from typing import Any, Callable, Optional, Union

from ..spec import TableBlock, ChartBlock, StatBlock, CalcBlock, Align
from ..aggregate import apply_agg


class ConnectorError(Exception):
    """Erreur d'acquisition ou de transformation de donnees."""


def _coerce_scalar(value: str) -> Union[str, int, float, None]:
    """Convertit une chaine en int/float quand c'est sans ambiguite, sinon la laisse telle quelle."""
    if value is None:
        return None
    s = value.strip()
    if s == "":
        return None
    try:
        return int(s)
    except ValueError:
        pass
    try:
        return float(s)
    except ValueError:
        return value


def coerce_records(records: list[dict]) -> list[dict]:
    """Coercition automatique par colonne : si toutes les valeurs non vides d'une
    colonne sont numeriques, la colonne entiere est convertie (int prioritaire sur
    float). Utile pour le CSV (tout arrive en texte) et les API mal typees."""
    if not records:
        return records
    columns = records[0].keys()
    coerced = [dict(r) for r in records]

    for col in columns:
        raw_values = [r.get(col) for r in coerced]
        parsed = [_coerce_scalar(v) if isinstance(v, str) else v for v in raw_values]
        non_null = [v for v in parsed if v is not None]
        if non_null and all(isinstance(v, (int, float)) for v in non_null):
            for r, v in zip(coerced, parsed):
                r[col] = v
    return coerced


class RecordSet:
    """Liste de dict + operations pretes a l'emploi vers les blocs de reportforge."""

    def __init__(self, records: list[dict], columns: Optional[list[str]] = None):
        self.records = records
        self.columns = columns or (list(records[0].keys()) if records else [])

    def __len__(self) -> int:
        return len(self.records)

    def __iter__(self):
        return iter(self.records)

    def __getitem__(self, i):
        return self.records[i]

    # -- transformations legeres --------------------------------------- #
    def filter(self, predicate: Callable[[dict], bool]) -> "RecordSet":
        return RecordSet([r for r in self.records if predicate(r)], self.columns)

    def select(self, *columns: str) -> "RecordSet":
        return RecordSet([{c: r.get(c) for c in columns} for r in self.records], list(columns))

    def sort(self, key: str, desc: bool = False) -> "RecordSet":
        return RecordSet(sorted(self.records, key=lambda r: (r.get(key) is None, r.get(key)), reverse=desc), self.columns)

    def limit(self, n: int) -> "RecordSet":
        return RecordSet(self.records[:n], self.columns)

    def group_by(self, key_field: str, value_field: str, agg: str = "sum") -> "OrderedDict[str, float]":
        buckets: "OrderedDict[str, list]" = OrderedDict()
        for r in self.records:
            k = r.get(key_field)
            buckets.setdefault(k, []).append(r.get(value_field) or 0)
        return OrderedDict((k, apply_agg(agg, v)) for k, v in buckets.items())

    # -- vers les blocs du rapport --------------------------------------- #
    def to_table_block(self, columns: Optional[list[str]] = None, col_span: int = 12,
                        title: Optional[str] = None, col_align: Optional[list[Align]] = None,
                        number_format: Optional[dict[int, str]] = None, zebra: bool = True,
                        limit: Optional[int] = None) -> TableBlock:
        cols = columns or self.columns
        rows_src = self.records[:limit] if limit else self.records
        rows = [[r.get(c) for c in cols] for r in rows_src]
        return TableBlock(col_span=col_span, title=title, headers=list(cols), rows=rows,
                           col_align=col_align, number_format=number_format, zebra=zebra)

    def to_chart_block(self, category_field: str, value_fields: list[str],
                        chart_type: str = "bar", agg: str = "sum", col_span: int = 12,
                        title: Optional[str] = None, colors: Optional[list[str]] = None,
                        show_legend: bool = True, show_values: bool = False,
                        sort_desc: bool = False, limit: Optional[int] = None) -> ChartBlock:
        series: dict[str, list[float]] = {}
        raw_categories: list = []
        for i, vf in enumerate(value_fields):
            grouped = self.group_by(category_field, vf, agg=agg)
            if i == 0:
                items = list(grouped.items())
                if sort_desc:
                    items.sort(key=lambda kv: kv[1], reverse=True)
                if limit:
                    items = items[:limit]
                raw_categories = [k for k, _ in items]
                series[vf] = [v for _, v in items]
            else:
                series[vf] = [grouped.get(k, 0) for k in raw_categories]
        categories = [str(k) for k in raw_categories]
        return ChartBlock(col_span=col_span, title=title, chart_type=chart_type,
                           categories=categories, series=series, colors=colors,
                           show_legend=show_legend, show_values=show_values)

    def _agg_value(self, value_field: str, agg: str) -> float:
        data = [r.get(value_field) for r in self.records if isinstance(r.get(value_field), (int, float))]
        return apply_agg(agg, data)

    def to_stat_block(self, value_field: str, agg: str = "sum", label: Optional[str] = None,
                       unit: str = "", col_span: int = 3, value_format: str = "{:,.0f}",
                       delta: Optional[float] = None) -> StatBlock:
        value = self._agg_value(value_field, agg)
        return StatBlock(col_span=col_span, label=label or value_field, value=value,
                          unit=unit, delta=delta, value_format=value_format)

    def to_calc_block(self, value_field: str, agg: str = "sum", label: Optional[str] = None,
                       unit: str = "", col_span: int = 3, value_format: str = "{:,.2f}",
                       transform: Optional[Callable[[float], float]] = None) -> CalcBlock:
        data = [r.get(value_field) for r in self.records if isinstance(r.get(value_field), (int, float))]
        return CalcBlock(col_span=col_span, label=label or value_field, data=data, agg=agg,
                          unit=unit, value_format=value_format, transform=transform)


class BaseConnector:
    """Interface commune : toute source expose `.records() -> RecordSet`."""

    def records(self) -> RecordSet:
        raise NotImplementedError
