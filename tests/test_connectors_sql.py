"""
Tests unitaires pour connectors/sql_connector.py.
"""
import pytest
import sqlite3
from reportforge.connectors.sql_connector import SQLConnector
from reportforge.connectors.base import ConnectorError


class TestSQLConnector:
    """Tests pour la classe SQLConnector."""

    def test_sql_connector_sqlite_path(self, temp_dir):
        """Test la création avec un chemin SQLite."""
        db_path = temp_dir / "test.db"
        conn = SQLConnector(sqlite_path=str(db_path))
        assert conn._connection is not None
        assert conn._sa_engine is None
        conn.close()

    def test_sql_connector_dbapi_connection(self, temp_dir):
        """Test la création avec une connexion DB-API."""
        db_path = temp_dir / "test.db"
        sqlite_conn = sqlite3.connect(db_path)
        conn = SQLConnector(connection=sqlite_conn)
        assert conn._connection is sqlite_conn
        assert conn._sa_engine is None
        conn.close()

    def test_sql_connector_sqlalchemy_missing(self):
        """Test l'erreur quand SQLAlchemy n'est pas installé."""
        # On ne peut pas vraiment tester cela sans désinstaller sqlalchemy
        # mais on peut vérifier que le code gère le cas
        pass

    def test_sql_connector_no_mode(self):
        """Test l'erreur quand aucun mode n'est spécifié."""
        with pytest.raises(ConnectorError, match="EXACTEMENT un de"):
            SQLConnector()

    def test_sql_connector_multiple_modes(self, temp_dir):
        """Test l'erreur quand plusieurs modes sont spécifiés."""
        db_path = temp_dir / "test.db"
        sqlite_conn = sqlite3.connect(db_path)
        with pytest.raises(ConnectorError, match="EXACTEMENT un de"):
            SQLConnector(connection=sqlite_conn, sqlite_path=str(db_path))
        sqlite_conn.close()

    def test_sql_connector_query_sqlite(self, temp_dir):
        """Test une requête avec SQLite."""
        db_path = temp_dir / "test.db"
        # Créer la base de données
        conn = sqlite3.connect(db_path)
        conn.execute("CREATE TABLE test (id INTEGER, name TEXT, value REAL)")
        conn.executemany("INSERT INTO test VALUES (?, ?, ?)", [
            (1, "A", 10.5),
            (2, "B", 20.5),
            (3, "C", 30.5),
        ])
        conn.commit()
        conn.close()

        # Tester avec SQLConnector
        sql_conn = SQLConnector(sqlite_path=str(db_path))
        rs = sql_conn.query("SELECT * FROM test ORDER BY id")
        assert len(rs) == 3
        assert rs.columns == ["id", "name", "value"]
        assert rs[0]["name"] == "A"
        assert rs[0]["value"] == 10.5
        sql_conn.close()

    def test_sql_connector_query_with_params(self, temp_dir):
        """Test une requête avec paramètres."""
        db_path = temp_dir / "test.db"
        conn = sqlite3.connect(db_path)
        conn.execute("CREATE TABLE test (id INTEGER, name TEXT, value REAL)")
        conn.executemany("INSERT INTO test VALUES (?, ?, ?)", [
            (1, "A", 10.5),
            (2, "B", 20.5),
            (3, "C", 30.5),
        ])
        conn.commit()
        conn.close()

        sql_conn = SQLConnector(sqlite_path=str(db_path))
        rs = sql_conn.query("SELECT * FROM test WHERE id = ?", (2,))
        assert len(rs) == 1
        assert rs[0]["name"] == "B"
        sql_conn.close()

    def test_sql_connector_query_error(self, temp_dir):
        """Test une requête invalide."""
        db_path = temp_dir / "test.db"
        conn = sqlite3.connect(db_path)
        conn.execute("CREATE TABLE test (id INTEGER)")
        conn.commit()
        conn.close()

        sql_conn = SQLConnector(sqlite_path=str(db_path))
        with pytest.raises(ConnectorError, match="Echec de la requete SQL"):
            sql_conn.query("SELECT * FROM nonexistent_table")
        sql_conn.close()

    def test_sql_connector_auto_types_enabled(self, temp_dir):
        """Test le typage automatique activé."""
        db_path = temp_dir / "test.db"
        conn = sqlite3.connect(db_path)
        conn.execute("CREATE TABLE test (id INTEGER, value REAL)")
        conn.execute("INSERT INTO test VALUES (1, 10.5)")
        conn.commit()
        conn.close()

        sql_conn = SQLConnector(sqlite_path=str(db_path), auto_types=True)
        rs = sql_conn.query("SELECT * FROM test")
        # SQLite renvoie déjà les types corrects
        assert isinstance(rs[0]["id"], int)
        assert isinstance(rs[0]["value"], float)
        sql_conn.close()

    def test_sql_connector_context_manager(self, temp_dir):
        """Test le context manager."""
        db_path = temp_dir / "test.db"
        conn = sqlite3.connect(db_path)
        conn.execute("CREATE TABLE test (id INTEGER)")
        conn.execute("INSERT INTO test VALUES (1)")
        conn.commit()
        conn.close()

        with SQLConnector(sqlite_path=str(db_path)) as sql_conn:
            rs = sql_conn.query("SELECT * FROM test")
            assert len(rs) == 1

    def test_sql_connector_close(self, temp_dir):
        """Test la fermeture explicite."""
        db_path = temp_dir / "test.db"
        conn = sqlite3.connect(db_path)
        conn.execute("CREATE TABLE test (id INTEGER)")
        conn.commit()
        conn.close()

        sql_conn = SQLConnector(sqlite_path=str(db_path))
        sql_conn.close()
        # Vérifier que la connexion est fermée (ne devrait pas lever d'erreur)
        sql_conn.close()  # Double close ne devrait pas planter

    def test_sql_connector_empty_result(self, temp_dir):
        """Test une requête qui ne retourne aucun résultat."""
        db_path = temp_dir / "test.db"
        conn = sqlite3.connect(db_path)
        conn.execute("CREATE TABLE test (id INTEGER)")
        conn.commit()
        conn.close()

        sql_conn = SQLConnector(sqlite_path=str(db_path))
        rs = sql_conn.query("SELECT * FROM test")
        assert len(rs) == 0
        sql_conn.close()
