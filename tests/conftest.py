"""
Fixtures communes pour les tests.
"""
import pytest
from pathlib import Path
from reportforge import (
    ReportSpec, Theme, GridConfig, BlockStyle,
    TextBlock, TableBlock, StatBlock, CalcBlock, ChartBlock, SpacerBlock,
)


@pytest.fixture
def sample_theme():
    """Thème de test."""
    return Theme(
        primary="#0F3D3E",
        secondary="#2E8B7A",
        accent="#E0A458",
        background="#FFFFFF",
        surface="#F2F7F6",
        text="#1B1B1B",
        font_family="Helvetica",
    )


@pytest.fixture
def sample_grid():
    """Grille de test."""
    return GridConfig(columns=12, col_gap_mm=4, row_gap_mm=5)


@pytest.fixture
def sample_spec(sample_theme, sample_grid):
    """Spécification de rapport de test."""
    return ReportSpec(
        title="Rapport de test",
        subtitle="Sous-titre de test",
        author="Test Author",
        theme=sample_theme,
        grid=sample_grid,
    )


@pytest.fixture
def sample_blocks():
    """Blocs de test."""
    return [
        TextBlock(col_span=12, level="heading", content="Introduction"),
        StatBlock(col_span=4, label="Ventes", value=12000, delta=8.2),
        CalcBlock(col_span=4, label="Moyenne", data=[10, 20, 30], agg="mean"),
        SpacerBlock(col_span=12, height_mm=3),
    ]


@pytest.fixture
def temp_dir(tmp_path):
    """Répertoire temporaire pour les fichiers de test."""
    return tmp_path


@pytest.fixture
def sample_csv_file(temp_dir):
    """Fichier CSV de test."""
    csv_path = temp_dir / "test.csv"
    import csv
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["produit", "region", "ca", "unites"])
        writer.writerow(["Essentiel", "Bujumbura", "12500", "120"])
        writer.writerow(["Essentiel", "Gitega", "8200", "80"])
        writer.writerow(["Confort", "Bujumbura", "21000", "60"])
    return csv_path


@pytest.fixture
def sample_records():
    """Données de test sous forme de liste de dict."""
    return [
        {"produit": "Essentiel", "region": "Bujumbura", "ca": 12500, "unites": 120},
        {"produit": "Essentiel", "region": "Gitega", "ca": 8200, "unites": 80},
        {"produit": "Confort", "region": "Bujumbura", "ca": 21000, "unites": 60},
    ]
