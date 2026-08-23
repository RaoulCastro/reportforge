"""
Tests unitaires pour connectors/base.py.
"""
import pytest
from reportforge.connectors.base import (
    RecordSet, BaseConnector, ConnectorError,
    _coerce_scalar, coerce_records,
)


class TestCoerceScalar:
    """Tests pour la fonction _coerce_scalar."""

    def test_coerce_scalar_int(self):
        """Test la conversion d'une chaîne en entier."""
        assert _coerce_scalar("42") == 42
        assert _coerce_scalar("12345") == 12345

    def test_coerce_scalar_float(self):
        """Test la conversion d'une chaîne en flottant."""
        assert _coerce_scalar("3.14") == 3.14
        assert _coerce_scalar("0.5") == 0.5

    def test_coerce_scalar_string(self):
        """Test qu'une chaîne non numérique reste une chaîne."""
        assert _coerce_scalar("hello") == "hello"
        assert _coerce_scalar("abc123") == "abc123"

    def test_coerce_scalar_none(self):
        """Test la conversion de None."""
        assert _coerce_scalar(None) is None

    def test_coerce_scalar_empty_string(self):
        """Test la conversion d'une chaîne vide."""
        assert _coerce_scalar("") is None
        assert _coerce_scalar("   ") is None

    def test_coerce_scalar_whitespace(self):
        """Test la conversion avec espaces."""
        assert _coerce_scalar("  42  ") == 42
        assert _coerce_scalar("  3.14  ") == 3.14


class TestCoerceRecords:
    """Tests pour la fonction coerce_records."""

    def test_coerce_records_empty(self):
        """Test avec une liste vide."""
        result = coerce_records([])
        assert result == []

    def test_coerce_records_numeric_columns(self):
        """Test la conversion de colonnes entièrement numériques."""
        records = [
            {"a": "1", "b": "2.5", "c": "text"},
            {"a": "3", "b": "4.5", "c": "more"},
        ]
        result = coerce_records(records)
        assert result[0]["a"] == 1
        assert result[0]["b"] == 2.5
        assert result[0]["c"] == "text"
        assert result[1]["a"] == 3
        assert result[1]["b"] == 4.5

    def test_coerce_records_mixed_types(self):
        """Test avec des types mixtes dans une colonne."""
        records = [
            {"a": "1", "b": "text"},
            {"a": "text", "b": "2"},
        ]
        result = coerce_records(records)
        # La colonne 'a' reste en string car mixte
        assert result[0]["a"] == "1"
        assert result[0]["b"] == "text"

    def test_coerce_records_with_none(self):
        """Test avec des valeurs None."""
        records = [
            {"a": "1", "b": None},
            {"a": "3", "b": "2"},
        ]
        result = coerce_records(records)
        assert result[0]["a"] == 1
        assert result[0]["b"] is None
        assert result[1]["a"] == 3
        assert result[1]["b"] == 2

    def test_coerce_records_preserves_non_strings(self):
        """Test que les valeurs non-string sont préservées."""
        records = [
            {"a": 1, "b": 2.5, "c": "text"},
        ]
        result = coerce_records(records)
        assert result[0]["a"] == 1
        assert result[0]["b"] == 2.5
        assert result[0]["c"] == "text"


class TestRecordSet:
    """Tests pour la classe RecordSet."""

    def test_recordset_creation(self, sample_records):
        """Test la création d'un RecordSet."""
        rs = RecordSet(sample_records)
        assert len(rs) == 3
        assert rs.columns == ["produit", "region", "ca", "unites"]

    def test_recordset_custom_columns(self, sample_records):
        """Test la création avec des colonnes personnalisées."""
        rs = RecordSet(sample_records, columns=["produit", "ca"])
        assert rs.columns == ["produit", "ca"]

    def test_recordset_iteration(self, sample_records):
        """Test l'itération sur un RecordSet."""
        rs = RecordSet(sample_records)
        items = list(rs)
        assert len(items) == 3
        assert items[0] == sample_records[0]

    def test_recordset_indexing(self, sample_records):
        """Test l'accès par index."""
        rs = RecordSet(sample_records)
        assert rs[0] == sample_records[0]
        assert rs[1] == sample_records[1]
        assert rs[2] == sample_records[2]

    def test_recordset_filter(self, sample_records):
        """Test la méthode filter."""
        rs = RecordSet(sample_records)
        filtered = rs.filter(lambda r: r["region"] == "Bujumbura")
        assert len(filtered) == 2
        assert all(r["region"] == "Bujumbura" for r in filtered)

    def test_recordset_select(self, sample_records):
        """Test la méthode select."""
        rs = RecordSet(sample_records)
        selected = rs.select("produit", "ca")
        assert len(selected.columns) == 2
        assert selected.columns == ["produit", "ca"]
        assert selected[0] == {"produit": "Essentiel", "ca": 12500}

    def test_recordset_sort_ascending(self, sample_records):
        """Test la méthode sort (croissant)."""
        rs = RecordSet(sample_records)
        sorted_rs = rs.sort("ca", desc=False)
        assert sorted_rs[0]["ca"] == 8200
        assert sorted_rs[2]["ca"] == 21000

    def test_recordset_sort_descending(self, sample_records):
        """Test la méthode sort (décroissant)."""
        rs = RecordSet(sample_records)
        sorted_rs = rs.sort("ca", desc=True)
        assert sorted_rs[0]["ca"] == 21000
        assert sorted_rs[2]["ca"] == 8200

    def test_recordset_limit(self, sample_records):
        """Test la méthode limit."""
        rs = RecordSet(sample_records)
        limited = rs.limit(2)
        assert len(limited) == 2

    def test_recordset_group_by_sum(self, sample_records):
        """Test la méthode group_by avec sum."""
        rs = RecordSet(sample_records)
        grouped = rs.group_by("region", "ca", agg="sum")
        assert "Bujumbura" in grouped
        assert grouped["Bujumbura"] == 33500  # 12500 + 21000
        assert "Gitega" in grouped
        assert grouped["Gitega"] == 8200

    def test_recordset_group_by_mean(self, sample_records):
        """Test la méthode group_by avec mean."""
        rs = RecordSet(sample_records)
        grouped = rs.group_by("produit", "ca", agg="mean")
        assert grouped["Essentiel"] == 10350  # (12500 + 8200) / 2

    def test_recordset_to_table_block(self, sample_records):
        """Test la conversion en TableBlock."""
        rs = RecordSet(sample_records)
        table = rs.to_table_block(col_span=12, title="Test")
        assert table.col_span == 12
        assert table.title == "Test"
        assert len(table.headers) == 4
        assert len(table.rows) == 3

    def test_recordset_to_table_block_with_limit(self, sample_records):
        """Test la conversion en TableBlock avec limite."""
        rs = RecordSet(sample_records)
        table = rs.to_table_block(col_span=12, limit=2)
        assert len(table.rows) == 2

    def test_recordset_to_chart_block(self, sample_records):
        """Test la conversion en ChartBlock."""
        rs = RecordSet(sample_records)
        chart = rs.to_chart_block(
            category_field="region",
            value_fields=["ca"],
            chart_type="bar",
        )
        assert chart.chart_type == "bar"
        assert len(chart.categories) == 2
        assert "ca" in chart.series

    def test_recordset_to_chart_block_sort_desc(self, sample_records):
        """Test la conversion en ChartBlock avec tri."""
        rs = RecordSet(sample_records)
        chart = rs.to_chart_block(
            category_field="region",
            value_fields=["ca"],
            chart_type="bar",
            sort_desc=True,
        )
        # Les catégories doivent être triées par valeur décroissante
        assert chart.categories[0] == "Bujumbura"
        assert chart.categories[1] == "Gitega"

    def test_recordset_to_stat_block(self, sample_records):
        """Test la conversion en StatBlock."""
        rs = RecordSet(sample_records)
        stat = rs.to_stat_block(value_field="ca", agg="sum", label="Total CA")
        assert stat.label == "Total CA"
        assert stat.value == 41700  # 12500 + 8200 + 21000

    def test_recordset_to_calc_block(self, sample_records):
        """Test la conversion en CalcBlock."""
        rs = RecordSet(sample_records)
        calc = rs.to_calc_block(value_field="ca", agg="mean", label="Moyenne CA")
        assert calc.label == "Moyenne CA"
        assert calc.agg == "mean"
        assert len(calc.data) == 3


class TestBaseConnector:
    """Tests pour la classe BaseConnector."""

    def test_base_connector_not_implemented(self):
        """Test que la méthode records lève NotImplementedError."""
        connector = BaseConnector()
        with pytest.raises(NotImplementedError):
            connector.records()


class TestConnectorError:
    """Tests pour l'exception ConnectorError."""

    def test_connector_error_creation(self):
        """Test la création de l'exception."""
        error = ConnectorError("Test error message")
        assert str(error) == "Test error message"
        assert isinstance(error, Exception)
