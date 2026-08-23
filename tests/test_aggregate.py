"""
Tests unitaires pour aggregate.py.
"""
import pytest
from reportforge.aggregate import AGG_FUNCS, apply_agg


class TestAggregate:
    """Tests pour les fonctions d'agrégation."""

    def test_agg_funcs_sum(self):
        """Test l'agrégation sum."""
        data = [1, 2, 3, 4, 5]
        result = AGG_FUNCS["sum"](data)
        assert result == 15

    def test_agg_funcs_mean(self):
        """Test l'agrégation mean."""
        data = [1, 2, 3, 4, 5]
        result = AGG_FUNCS["mean"](data)
        assert result == 3.0

    def test_agg_funcs_mean_empty(self):
        """Test l'agrégation mean avec liste vide."""
        data = []
        result = AGG_FUNCS["mean"](data)
        assert result == 0

    def test_agg_funcs_median(self):
        """Test l'agrégation median."""
        data = [1, 2, 3, 4, 5]
        result = AGG_FUNCS["median"](data)
        assert result == 3

    def test_agg_funcs_median_even(self):
        """Test l'agrégation median avec nombre pair d'éléments."""
        data = [1, 2, 3, 4]
        result = AGG_FUNCS["median"](data)
        # Pour une liste de 4 éléments, median prend l'élément à l'index 2 (0-based)
        assert result == 3

    def test_agg_funcs_median_empty(self):
        """Test l'agrégation median avec liste vide."""
        data = []
        result = AGG_FUNCS["median"](data)
        assert result == 0

    def test_agg_funcs_min(self):
        """Test l'agrégation min."""
        data = [5, 2, 8, 1, 9]
        result = AGG_FUNCS["min"](data)
        assert result == 1

    def test_agg_funcs_min_empty(self):
        """Test l'agrégation min avec liste vide."""
        data = []
        result = AGG_FUNCS["min"](data)
        assert result == 0

    def test_agg_funcs_max(self):
        """Test l'agrégation max."""
        data = [5, 2, 8, 1, 9]
        result = AGG_FUNCS["max"](data)
        assert result == 9

    def test_agg_funcs_max_empty(self):
        """Test l'agrégation max avec liste vide."""
        data = []
        result = AGG_FUNCS["max"](data)
        assert result == 0

    def test_agg_funcs_count(self):
        """Test l'agrégation count."""
        data = [1, 2, 3, 4, 5]
        result = AGG_FUNCS["count"](data)
        assert result == 5

    def test_apply_agg_sum(self):
        """Test apply_agg avec sum."""
        data = [1, 2, 3, 4, 5]
        result = apply_agg("sum", data)
        assert result == 15

    def test_apply_agg_mean(self):
        """Test apply_agg avec mean."""
        data = [1, 2, 3, 4, 5]
        result = apply_agg("mean", data)
        assert result == 3.0

    def test_apply_agg_invalid_name(self):
        """Test apply_agg avec un nom d'agrégation invalide."""
        data = [1, 2, 3]
        with pytest.raises(ValueError, match="Agregation 'invalid' inconnue"):
            apply_agg("invalid", data)

    def test_apply_agg_with_negative_numbers(self):
        """Test apply_agg avec des nombres négatifs."""
        data = [-1, -2, 3, 4]
        result = apply_agg("sum", data)
        assert result == 4

    def test_apply_agg_with_floats(self):
        """Test apply_agg avec des nombres flottants."""
        data = [1.5, 2.5, 3.0]
        result = apply_agg("mean", data)
        assert result == pytest.approx(2.3333333333333335)
