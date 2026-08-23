"""
reportforge.connectors.api_connector
=======================================
Lecture directe depuis une API HTTP (JSON) -> RecordSet -> blocs du rapport.

    from reportforge.connectors import APIConnector

    conn = APIConnector(
        "https://api.exemple.com/v1/ventes",
        params={"periode": "2026-T3"},
        bearer_token="xxx",
        json_path="data.results",       # chemin vers la liste d'enregistrements
    )
    rs = conn.records()
    stat = rs.to_stat_block(value_field="montant", agg="sum", label="CA total")

Pagination automatique (optionnelle) via `next_url_path` : chemin JSON,
dans chaque reponse, pointant vers l'URL de la page suivante (motif REST
courant). S'arrete a `max_pages` ou quand le chemin ne resout plus rien.
"""

from __future__ import annotations
import re
from typing import Any, Optional, Callable

from .base import BaseConnector, RecordSet, coerce_records, ConnectorError

try:
    import requests
except ImportError:  # pragma: no cover
    requests = None


def _resolve_path(data: Any, path: str) -> Any:
    """Resout un chemin type 'data.items[0].list' dans un objet JSON deserialise."""
    if not path:
        return data
    cur = data
    for part in path.split("."):
        m = re.match(r"^([^\[\]]*)((?:\[\d+\])*)$", part)
        key, idx_part = m.group(1), m.group(2)
        if key:
            if not isinstance(cur, dict) or key not in cur:
                raise ConnectorError(f"Chemin JSON invalide : cle '{key}' absente (chemin '{path}').")
            cur = cur[key]
        for idx in re.findall(r"\[(\d+)\]", idx_part):
            i = int(idx)
            if not isinstance(cur, list) or i >= len(cur):
                raise ConnectorError(f"Chemin JSON invalide : index [{i}] hors limites (chemin '{path}').")
            cur = cur[i]
    return cur


class APIConnector(BaseConnector):
    def __init__(self, url: str, method: str = "GET", headers: Optional[dict] = None,
                 params: Optional[dict] = None, json_body: Optional[dict] = None,
                 bearer_token: Optional[str] = None, auth: Optional[tuple] = None,
                 json_path: Optional[str] = None, timeout: float = 15.0,
                 next_url_path: Optional[str] = None, max_pages: int = 1,
                 auto_types: bool = True):
        if requests is None:
            raise ConnectorError("APIConnector necessite le paquet 'requests' (pip install requests).")
        self.url = url
        self.method = method.upper()
        self.headers = dict(headers or {})
        if bearer_token:
            self.headers["Authorization"] = f"Bearer {bearer_token}"
        self.params = params or {}
        self.json_body = json_body
        self.auth = auth
        self.json_path = json_path
        self.timeout = timeout
        self.next_url_path = next_url_path
        self.max_pages = max(1, max_pages)
        self.auto_types = auto_types

    def _fetch_page(self, url: str, params: Optional[dict]) -> Any:
        try:
            resp = requests.request(
                self.method, url, headers=self.headers, params=params,
                json=self.json_body, auth=self.auth, timeout=self.timeout,
            )
            resp.raise_for_status()
        except requests.exceptions.RequestException as e:
            raise ConnectorError(f"Echec de la requete API vers '{url}' : {e}") from e
        try:
            return resp.json()
        except ValueError as e:
            raise ConnectorError(f"Reponse non JSON recue depuis '{url}'.") from e

    def records(self) -> RecordSet:
        all_rows: list[dict] = []
        url, params = self.url, self.params
        columns: list[str] = []

        for page in range(self.max_pages):
            payload = self._fetch_page(url, params if page == 0 else None)
            extracted = _resolve_path(payload, self.json_path) if self.json_path else payload

            if isinstance(extracted, dict):
                extracted = [extracted]
            if not isinstance(extracted, list):
                raise ConnectorError(
                    "Le chemin JSON resolu ne pointe pas vers une liste d'objets "
                    f"(type recu : {type(extracted).__name__}). Precise json_path=."
                )
            all_rows.extend(r for r in extracted if isinstance(r, dict))
            if not columns and all_rows:
                columns = list(all_rows[0].keys())

            if not self.next_url_path or page == self.max_pages - 1:
                break
            try:
                next_url = _resolve_path(payload, self.next_url_path)
            except ConnectorError:
                break
            if not next_url:
                break
            url = next_url

        if not all_rows:
            raise ConnectorError("Aucun enregistrement recupere depuis l'API (liste vide).")
        if self.auto_types:
            all_rows = coerce_records(all_rows)
        return RecordSet(all_rows, columns=columns)
