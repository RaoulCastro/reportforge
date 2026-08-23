"""
reportforge.connectors.sql_connector
=======================================
Lecture directe depuis une base SQL -> RecordSet -> blocs du rapport.

Trois modes, au choix, pour ne jamais imposer un driver precis :

1) Zero dependance (SQLite, via la stdlib) :
    conn = SQLConnector(sqlite_path="ventes.db")

2) N'importe quelle connexion DB-API 2.0 deja etablie par l'appelant
   (psycopg2, pymysql, mysql-connector-python, cx_Oracle, ...) :
    import psycopg2
    conn = SQLConnector(connection=psycopg2.connect(...))

3) SQLAlchemy (si installe cote utilisateur), pour beneficier du pool
   de connexions et du support multi-SGBD unifie :
    conn = SQLConnector(sqlalchemy_url="postgresql://user:pwd@host/db")

Dans les 3 cas :
    rs = conn.query("SELECT region, SUM(ca) AS ca FROM ventes GROUP BY region")
    chart = rs.to_chart_block(category_field="region", value_fields=["ca"])
"""

from __future__ import annotations
import sqlite3
from typing import Any, Optional

from .base import BaseConnector, RecordSet, coerce_records, ConnectorError


class SQLConnector(BaseConnector):
    def __init__(self, connection: Any = None, sqlite_path: Optional[str] = None,
                 sqlalchemy_url: Optional[str] = None, auto_types: bool = False):
        modes = [connection is not None, sqlite_path is not None, sqlalchemy_url is not None]
        if sum(modes) != 1:
            raise ConnectorError(
                "SQLConnector attend EXACTEMENT un de : connection= | sqlite_path= | sqlalchemy_url="
            )
        self.auto_types = auto_types
        self._sa_engine = None
        self._connection = None

        if sqlite_path is not None:
            self._connection = sqlite3.connect(sqlite_path)
            self._connection.row_factory = sqlite3.Row
        elif connection is not None:
            self._connection = connection
        else:
            try:
                import sqlalchemy
            except ImportError as e:
                raise ConnectorError(
                    "sqlalchemy_url= necessite le paquet 'sqlalchemy' (pip install sqlalchemy "
                    "ainsi que le driver du SGBD cible, ex: psycopg2-binary pour PostgreSQL)."
                ) from e
            self._sa_engine = sqlalchemy.create_engine(sqlalchemy_url)

    def query(self, sql: str, params: Optional[dict | tuple] = None) -> RecordSet:
        if self._sa_engine is not None:
            return self._query_sqlalchemy(sql, params)
        return self._query_dbapi(sql, params)

    def _query_dbapi(self, sql: str, params) -> RecordSet:
        cur = self._connection.cursor()
        try:
            cur.execute(sql, params or ())
            columns = [d[0] for d in cur.description]
            rows = [dict(zip(columns, row)) for row in cur.fetchall()]
        except Exception as e:
            raise ConnectorError(f"Echec de la requete SQL : {e}") from e
        finally:
            cur.close()
        if self.auto_types:
            rows = coerce_records(rows)
        return RecordSet(rows, columns=columns)

    def _query_sqlalchemy(self, sql: str, params) -> RecordSet:
        from sqlalchemy import text
        with self._sa_engine.connect() as conn:
            try:
                result = conn.execute(text(sql), params or {})
                columns = list(result.keys())
                rows = [dict(zip(columns, row)) for row in result.fetchall()]
            except Exception as e:
                raise ConnectorError(f"Echec de la requete SQL (sqlalchemy) : {e}") from e
        if self.auto_types:
            rows = coerce_records(rows)
        return RecordSet(rows, columns=columns)

    def close(self):
        if self._connection is not None:
            self._connection.close()
        if self._sa_engine is not None:
            self._sa_engine.dispose()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
