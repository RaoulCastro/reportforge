"""
Tests unitaires pour layout.py.
"""
import pytest
from reportforge.layout import pack_rows
from reportforge.spec import TextBlock, StatBlock, SpacerBlock


class TestPackRows:
    """Tests pour la fonction pack_rows."""

    def test_pack_rows_empty(self, sample_grid):
        """Test avec une liste vide de blocs."""
        result = pack_rows([], sample_grid)
        assert result == []

    def test_pack_rows_single_block(self, sample_grid):
        """Test avec un seul bloc."""
        block = TextBlock(col_span=12)
        result = pack_rows([block], sample_grid)
        assert len(result) == 1
        assert result[0] == [block]

    def test_pack_rows_full_row(self, sample_grid):
        """Test avec une ligne complète (12 colonnes)."""
        blocks = [
            TextBlock(col_span=4),
            TextBlock(col_span=4),
            TextBlock(col_span=4),
        ]
        result = pack_rows(blocks, sample_grid)
        assert len(result) == 1
        assert len(result[0]) == 3

    def test_pack_rows_wrap_to_next_line(self, sample_grid):
        """Test le passage à la ligne quand le bloc ne rentre plus."""
        blocks = [
            TextBlock(col_span=8),
            TextBlock(col_span=6),  # Ne rentre pas (8+6=14 > 12)
        ]
        result = pack_rows(blocks, sample_grid)
        assert len(result) == 2
        assert len(result[0]) == 1
        assert len(result[1]) == 1

    def test_pack_rows_multiple_lines(self, sample_grid):
        """Test avec plusieurs lignes."""
        blocks = [
            TextBlock(col_span=6),
            TextBlock(col_span=6),
            TextBlock(col_span=4),
            TextBlock(col_span=4),
            TextBlock(col_span=4),
        ]
        result = pack_rows(blocks, sample_grid)
        assert len(result) == 3
        assert len(result[0]) == 2
        assert len(result[1]) == 3

    def test_pack_rows_col_span_exceeds_grid(self, sample_grid):
        """Test avec un col_span qui dépasse la grille."""
        block = TextBlock(col_span=20)
        result = pack_rows([block], sample_grid)
        assert len(result) == 1
        # Le col_span doit être limité à la taille de la grille
        assert result[0][0].col_span == 12

    def test_pack_rows_col_span_zero(self, sample_grid):
        """Test avec un col_span de 0."""
        block = TextBlock(col_span=0)
        result = pack_rows([block], sample_grid)
        assert len(result) == 1
        # Le col_span doit être au minimum 1
        assert result[0][0].col_span == 1

    def test_pack_rows_negative_col_span(self, sample_grid):
        """Test avec un col_span négatif."""
        block = TextBlock(col_span=-4)
        result = pack_rows([block], sample_grid)
        assert len(result) == 1
        # Le col_span doit être au minimum 1
        assert result[0][0].col_span == 1

    def test_pack_rows_different_block_types(self, sample_grid):
        """Test avec différents types de blocs."""
        blocks = [
            TextBlock(col_span=6),
            StatBlock(col_span=6),
            SpacerBlock(col_span=12),
        ]
        result = pack_rows(blocks, sample_grid)
        assert len(result) == 2
        assert len(result[0]) == 2
        assert len(result[1]) == 1

    def test_pack_rows_complex_layout(self, sample_grid):
        """Test un layout complexe."""
        blocks = [
            TextBlock(col_span=12),  # Ligne 1: plein
            TextBlock(col_span=4),
            TextBlock(col_span=4),
            TextBlock(col_span=4),   # Ligne 2: 3 blocs de 4
            TextBlock(col_span=8),
            TextBlock(col_span=4),   # Ligne 3: 2 blocs
            TextBlock(col_span=6),
            TextBlock(col_span=6),   # Ligne 4: 2 blocs de 6
        ]
        result = pack_rows(blocks, sample_grid)
        assert len(result) == 4
        assert len(result[0]) == 1
        assert len(result[1]) == 3
        assert len(result[2]) == 2
        assert len(result[3]) == 2

    def test_pack_rows_custom_grid_columns(self):
        """Test avec une grille personnalisée (6 colonnes)."""
        grid = type("Grid", (), {"columns": 6, "row_gap_mm": 4.0, "col_gap_mm": 4.0})()
        blocks = [
            TextBlock(col_span=3),
            TextBlock(col_span=3),
            TextBlock(col_span=4),  # Ne rentre pas (3+4=7 > 6)
        ]
        result = pack_rows(blocks, grid)
        assert len(result) == 2
        assert len(result[0]) == 2
        assert len(result[1]) == 1
