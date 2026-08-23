"""
reportforge.connectors.csv_connector
======================================
Lecture directe d'un fichier CSV -> RecordSet -> blocs du rapport.

    from reportforge.connectors import CSVConnector

    conn = CSVConnector("ventes.csv", delimiter=";")
    rs = conn.records()
    table = rs.to_table_block(col_span=12, title="Ventes")
    chart = rs.to_chart_block(category_field="region", value_fields=["ca"], chart_type="bar")
"""

from __future__ import annotations
import csv
from pathlib import Path
from typing import Optional

from .base import BaseConnector, RecordSet, coerce_records, ConnectorError


class CSVConnector(BaseConnector):
    def __init__(self, path: str, delimiter: str = ",", encoding: str = "utf-8",
                 auto_types: bool = True):
        self.path = Path(path)
        self.delimiter = delimiter
        self.encoding = encoding
        self.auto_types = auto_types
        if not self.path.exists():
            raise ConnectorError(f"Fichier CSV introuvable : {self.path}")

    def records(self) -> RecordSet:
        with open(self.path, newline="", encoding=self.encoding) as f:
            reader = csv.DictReader(f, delimiter=self.delimiter)
            rows = [dict(row) for row in reader]
            columns = reader.fieldnames or []
        if not rows:
            raise ConnectorError(f"Le fichier CSV '{self.path}' est vide ou sans en-tete.")
        if self.auto_types:
            rows = coerce_records(rows)
        return RecordSet(rows, columns=list(columns))
