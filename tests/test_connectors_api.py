"""
Tests unitaires pour connectors/api_connector.py.
"""
import pytest
import json
import threading
import http.server
import socketserver
import time
from reportforge.connectors.api_connector import APIConnector, _resolve_path
from reportforge.connectors.base import ConnectorError


class TestResolvePath:
    """Tests pour la fonction _resolve_path."""

    def test_resolve_path_empty(self):
        """Test avec un chemin vide."""
        data = {"key": "value"}
        result = _resolve_path(data, "")
        assert result == data

    def test_resolve_path_simple(self):
        """Test un chemin simple."""
        data = {"key": "value"}
        result = _resolve_path(data, "key")
        assert result == "value"

    def test_resolve_path_nested(self):
        """Test un chemin imbriqué."""
        data = {"level1": {"level2": {"level3": "value"}}}
        result = _resolve_path(data, "level1.level2.level3")
        assert result == "value"

    def test_resolve_path_array_index(self):
        """Test avec un index de tableau."""
        data = {"items": [{"name": "A"}, {"name": "B"}]}
        result = _resolve_path(data, "items[0]")
        assert result == {"name": "A"}

    def test_resolve_path_array_nested(self):
        """Test avec un tableau imbriqué."""
        data = {"data": {"results": [{"id": 1}, {"id": 2}]}}
        result = _resolve_path(data, "data.results[1]")
        assert result == {"id": 2}

    def test_resolve_path_invalid_key(self):
        """Test avec une clé invalide."""
        data = {"key": "value"}
        with pytest.raises(ConnectorError, match="cle 'invalid' absente"):
            _resolve_path(data, "invalid")

    def test_resolve_path_invalid_index(self):
        """Test avec un index invalide."""
        data = {"items": [{"name": "A"}]}
        with pytest.raises(ConnectorError, match="index \\[1\\] hors limites"):
            _resolve_path(data, "items[1]")


class TestAPIConnector:
    """Tests pour la classe APIConnector."""

    def test_api_connector_creation(self):
        """Test la création d'un APIConnector."""
        conn = APIConnector("http://example.com/api")
        assert conn.url == "http://example.com/api"
        assert conn.method == "GET"
        assert conn.headers == {}
        assert conn.params == {}
        assert conn.json_path is None
        assert conn.timeout == 15.0
        assert conn.max_pages == 1

    def test_api_connector_custom_method(self):
        """Test avec une méthode personnalisée."""
        conn = APIConnector("http://example.com/api", method="POST")
        assert conn.method == "POST"

    def test_api_connector_bearer_token(self):
        """Test avec un bearer token."""
        conn = APIConnector("http://example.com/api", bearer_token="token123")
        assert "Authorization" in conn.headers
        assert conn.headers["Authorization"] == "Bearer token123"

    def test_api_connector_headers(self):
        """Test avec des headers personnalisés."""
        conn = APIConnector("http://example.com/api", headers={"X-Custom": "value"})
        assert conn.headers["X-Custom"] == "value"

    def test_api_connector_json_path(self):
        """Test avec un json_path."""
        conn = APIConnector("http://example.com/api", json_path="data.results")
        assert conn.json_path == "data.results"

    def test_api_connector_pagination(self):
        """Test avec la pagination."""
        conn = APIConnector(
            "http://example.com/api",
            next_url_path="data.next",
            max_pages=5,
        )
        assert conn.next_url_path == "data.next"
        assert conn.max_pages == 5

    def test_api_connector_requests_missing(self, monkeypatch):
        """Test l'erreur quand requests n'est pas installé."""
        monkeypatch.setattr("reportforge.connectors.api_connector.requests", None)
        with pytest.raises(ConnectorError, match="necessite le paquet 'requests'"):
            APIConnector("http://example.com/api")

    def test_api_connector_simple_server(self):
        """Test avec un serveur HTTP simple."""
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                payload = {"data": {"results": [{"id": 1}, {"id": 2}]}}
                body = json.dumps(payload).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            def log_message(self, *a): pass

        class ReuseAddrServer(socketserver.TCPServer):
            allow_reuse_address = True
        srv = ReuseAddrServer(("127.0.0.1", 8933), Handler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        time.sleep(0.2)

        try:
            conn = APIConnector("http://127.0.0.1:8933/api", json_path="data.results")
            rs = conn.records()
            assert len(rs) == 2
            assert rs[0]["id"] == 1
        finally:
            srv.shutdown()

    def test_api_connector_no_json_path(self):
        """Test sans json_path (données à la racine)."""
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                payload = [{"id": 1}, {"id": 2}]
                body = json.dumps(payload).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            def log_message(self, *a): pass

        class ReuseAddrServer(socketserver.TCPServer):
            allow_reuse_address = True
        srv = ReuseAddrServer(("127.0.0.1", 8934), Handler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        time.sleep(0.2)

        try:
            conn = APIConnector("http://127.0.0.1:8934/api")
            rs = conn.records()
            assert len(rs) == 2
        finally:
            srv.shutdown()

    def test_api_connector_error_response(self):
        """Test avec une réponse d'erreur."""
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(404)
                self.end_headers()
            def log_message(self, *a): pass

        class ReuseAddrServer(socketserver.TCPServer):
            allow_reuse_address = True
        srv = ReuseAddrServer(("127.0.0.1", 8935), Handler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        time.sleep(0.2)

        try:
            conn = APIConnector("http://127.0.0.1:8935/api")
            with pytest.raises(ConnectorError, match="Echec de la requete API"):
                conn.records()
        finally:
            srv.shutdown()

    def test_api_connector_non_json_response(self):
        """Test avec une réponse non-JSON."""
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                body = b"Not JSON"
                self.send_response(200)
                self.send_header("Content-Type", "text/plain")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            def log_message(self, *a): pass

        class ReuseAddrServer(socketserver.TCPServer):
            allow_reuse_address = True
        srv = ReuseAddrServer(("127.0.0.1", 8936), Handler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        time.sleep(0.2)

        try:
            conn = APIConnector("http://127.0.0.1:8936/api")
            with pytest.raises(ConnectorError, match="Reponse non JSON"):
                conn.records()
        finally:
            srv.shutdown()

    def test_api_connector_empty_results(self):
        """Test avec des résultats vides."""
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                payload = {"data": {"results": []}}
                body = json.dumps(payload).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            def log_message(self, *a): pass

        class ReuseAddrServer(socketserver.TCPServer):
            allow_reuse_address = True
        srv = ReuseAddrServer(("127.0.0.1", 8937), Handler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        time.sleep(0.2)

        try:
            conn = APIConnector("http://127.0.0.1:8937/api", json_path="data.results")
            with pytest.raises(ConnectorError, match="Aucun enregistrement"):
                conn.records()
        finally:
            srv.shutdown()

    def test_api_connector_pagination(self):
        """Test la pagination automatique."""
        class Handler(http.server.BaseHTTPRequestHandler):
            page = 0
            def do_GET(self):
                if self.page == 0:
                    payload = {"data": {"results": [{"id": 1}], "next": "http://127.0.0.1:8938/page2"}}
                    self.page = 1
                else:
                    # Page 2 : plus de champ "next", la pagination s'arrête
                    payload = {"data": {"results": [{"id": 2}]}}
                body = json.dumps(payload).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            def log_message(self, *a): pass

        class ReuseAddrServer(socketserver.TCPServer):
            allow_reuse_address = True
        srv = ReuseAddrServer(("127.0.0.1", 8938), Handler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        time.sleep(0.2)

        try:
            conn = APIConnector(
                "http://127.0.0.1:8938/api",
                json_path="data.results",
                next_url_path="data.next",
                max_pages=2,
            )
            rs = conn.records()
            assert len(rs) == 2
        finally:
            srv.shutdown()
