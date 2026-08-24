"""
Tests unitaires pour connectors/csv_connector.py.
"""
import pytest
import csv
from pathlib import Path
from reportforge.connectors.csv_connector import CSVConnector
from reportforge.connectors.base import ConnectorError


class TestCSVConnector:
    """Tests pour la classe CSVConnector."""

    def test_csv_connector_creation(self, sample_csv_file):
        """Test la création d'un CSVConnector."""
        conn = CSVConnector(sample_csv_file)
        assert conn.path == Path(sample_csv_file)
        assert conn.delimiter == ","
        assert conn.encoding == "utf-8"
        assert conn.auto_types is True

    def test_csv_connector_custom_delimiter(self, sample_csv_file):
        """Test avec un délimiteur personnalisé."""
        conn = CSVConnector(sample_csv_file, delimiter=";")
        assert conn.delimiter == ";"

    def test_csv_connector_custom_encoding(self, sample_csv_file):
        """Test avec un encodage personnalisé."""
        conn = CSVConnector(sample_csv_file, encoding="latin-1")
        assert conn.encoding == "latin-1"

    def test_csv_connector_auto_types_false(self, sample_csv_file):
        """Test avec auto_types désactivé."""
        conn = CSVConnector(sample_csv_file, auto_types=False)
        assert conn.auto_types is False

    def test_csv_connector_file_not_found(self, temp_dir):
        """Test l'erreur quand le fichier n'existe pas."""
        with pytest.raises(ConnectorError, match="Fichier CSV introuvable"):
            CSVConnector(temp_dir / "nonexistent.csv")

    def test_csv_connector_records(self, sample_csv_file):
        """Test la lecture des enregistrements."""
        conn = CSVConnector(sample_csv_file)
        rs = conn.records()
        assert len(rs) == 3
        assert rs.columns == ["produit", "region", "ca", "unites"]
        assert rs[0]["produit"] == "Essentiel"
        assert rs[0]["region"] == "Bujumbura"

    def test_csv_connector_auto_types_enabled(self, sample_csv_file):
        """Test le typage automatique activé."""
        conn = CSVConnector(sample_csv_file, auto_types=True)
        rs = conn.records()
        # Les colonnes numériques doivent être converties
        assert isinstance(rs[0]["ca"], int)
        assert isinstance(rs[0]["unites"], int)
        assert rs[0]["ca"] == 12500
        assert rs[0]["unites"] == 120

    def test_csv_connector_auto_types_disabled(self, sample_csv_file):
        """Test le typage automatique désactivé."""
        conn = CSVConnector(sample_csv_file, auto_types=False)
        rs = conn.records()
        # Les colonnes doivent rester en string
        assert isinstance(rs[0]["ca"], str)
        assert isinstance(rs[0]["unites"], str)
        assert rs[0]["ca"] == "12500"
        assert rs[0]["unites"] == "120"

    def test_csv_connector_empty_file(self, temp_dir):
        """Test avec un fichier CSV vide."""
        empty_csv = temp_dir / "empty.csv"
        empty_csv.write_text("")
        conn = CSVConnector(empty_csv)
        with pytest.raises(ConnectorError, match="vide ou sans en-tete"):
            conn.records()

    def test_csv_connector_only_headers(self, temp_dir):
        """Test avec un fichier CSV contenant seulement les en-têtes."""
        headers_csv = temp_dir / "headers.csv"
        with open(headers_csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["a", "b", "c"])
        conn = CSVConnector(headers_csv)
        with pytest.raises(ConnectorError, match="vide ou sans en-tete"):
            conn.records()

    def test_csv_connector_semicolon_delimiter(self, temp_dir):
        """Test avec un délimiteur point-virgule."""
        csv_path = temp_dir / "semicolon.csv"
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(["produit", "region", "ca"])
            writer.writerow(["Essentiel", "Bujumbura", "12500"])
        conn = CSVConnector(csv_path, delimiter=";")
        rs = conn.records()
        assert len(rs) == 1
        assert rs[0]["produit"] == "Essentiel"

    def test_csv_connector_special_characters(self, temp_dir):
        """Test avec des caractères spéciaux."""
        csv_path = temp_dir / "special.csv"
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["nom", "valeur"])
            writer.writerow(["Café", "100"])
            writer.writerow(["Thé", "200"])
        conn = CSVConnector(csv_path)
        rs = conn.records()
        assert rs[0]["nom"] == "Café"
        assert rs[1]["nom"] == "Thé"
