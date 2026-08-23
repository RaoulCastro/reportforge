"""
Tests unitaires pour spec.py.
"""
import pytest
from reportforge.spec import (
    Theme, GridConfig, BlockStyle,
    TextBlock, TableBlock, StatBlock, CalcBlock, ChartBlock, SpacerBlock,
    ReportSpec,
)


class TestTheme:
    """Tests pour la classe Theme."""

    def test_theme_default_values(self):
        """Test que les valeurs par défaut sont correctes."""
        theme = Theme()
        assert theme.primary == "#1F3A5F"
        assert theme.secondary == "#4C7EA8"
        assert theme.accent == "#E8813C"
        assert theme.background == "#FFFFFF"
        assert theme.surface == "#F5F7FA"
        assert theme.text == "#1A1A1A"
        assert theme.font_family == "Helvetica"
        assert theme.base_font_size == 10
        assert theme.title_font_size == 22
        assert theme.heading_font_size == 14
        assert theme.small_font_size == 8
        assert theme.page_size == "A4"
        assert theme.margin_mm == 16.0
        assert theme.block_padding_mm == 3.5
        assert theme.radius_mm == 1.5

    def test_theme_custom_values(self):
        """Test que les valeurs personnalisées sont appliquées."""
        theme = Theme(
            primary="#FF0000",
            font_family="Times",
            base_font_size=12,
        )
        assert theme.primary == "#FF0000"
        assert theme.font_family == "Times"
        assert theme.base_font_size == 12

    def test_theme_font_map(self):
        """Test le mappage des polices."""
        theme = Theme(font_family="Helvetica")
        font_map = theme.font_map()
        assert font_map["pdf"] == "Helvetica"
        assert font_map["pdf_bold"] == "Helvetica-Bold"
        assert "Helvetica" in font_map["css"]

        theme = Theme(font_family="Times")
        font_map = theme.font_map()
        assert font_map["pdf"] == "Times-Roman"
        assert font_map["pdf_bold"] == "Times-Bold"

        theme = Theme(font_family="Courier")
        font_map = theme.font_map()
        assert font_map["pdf"] == "Courier"
        assert font_map["pdf_bold"] == "Courier-Bold"

        theme = Theme(font_family="Unknown")
        font_map = theme.font_map()
        # Devrait revenir à Helvetica par défaut
        assert font_map["pdf"] == "Helvetica"


class TestGridConfig:
    """Tests pour la classe GridConfig."""

    def test_grid_default_values(self):
        """Test que les valeurs par défaut sont correctes."""
        grid = GridConfig()
        assert grid.columns == 12
        assert grid.row_gap_mm == 4.0
        assert grid.col_gap_mm == 4.0

    def test_grid_custom_values(self):
        """Test que les valeurs personnalisées sont appliquées."""
        grid = GridConfig(columns=6, row_gap_mm=2.0, col_gap_mm=3.0)
        assert grid.columns == 6
        assert grid.row_gap_mm == 2.0
        assert grid.col_gap_mm == 3.0


class TestBlockStyle:
    """Tests pour la classe BlockStyle."""

    def test_block_style_default_values(self):
        """Test que les valeurs par défaut sont correctes."""
        style = BlockStyle()
        assert style.background is None
        assert style.text_color is None
        assert style.align == "left"
        assert style.font_size is None
        assert style.bold is False
        assert style.border is True
        assert style.padding_mm is None

    def test_block_style_custom_values(self):
        """Test que les valeurs personnalisées sont appliquées."""
        style = BlockStyle(
            background="#FF0000",
            text_color="#00FF00",
            align="center",
            font_size=14,
            bold=True,
            border=False,
            padding_mm=5.0,
        )
        assert style.background == "#FF0000"
        assert style.text_color == "#00FF00"
        assert style.align == "center"
        assert style.font_size == 14
        assert style.bold is True
        assert style.border is False
        assert style.padding_mm == 5.0


class TestTextBlock:
    """Tests pour la classe TextBlock."""

    def test_text_block_default_values(self):
        """Test que les valeurs par défaut sont correctes."""
        block = TextBlock()
        assert block.col_span == 12
        assert block.content == ""
        assert block.level == "paragraph"

    def test_text_block_custom_values(self):
        """Test que les valeurs personnalisées sont appliquées."""
        block = TextBlock(
            col_span=6,
            content="Test content",
            level="heading",
        )
        assert block.col_span == 6
        assert block.content == "Test content"
        assert block.level == "heading"


class TestTableBlock:
    """Tests pour la classe TableBlock."""

    def test_table_block_default_values(self):
        """Test que les valeurs par défaut sont correctes."""
        block = TableBlock()
        assert block.col_span == 12
        assert block.headers == []
        assert block.rows == []
        assert block.col_widths_ratio is None
        assert block.col_align is None
        assert block.zebra is True
        assert block.number_format is None

    def test_table_block_custom_values(self):
        """Test que les valeurs personnalisées sont appliquées."""
        block = TableBlock(
            col_span=6,
            headers=["A", "B"],
            rows=[[1, 2], [3, 4]],
            col_align=["left", "right"],
            zebra=False,
        )
        assert block.col_span == 6
        assert block.headers == ["A", "B"]
        assert block.rows == [[1, 2], [3, 4]]
        assert block.col_align == ["left", "right"]
        assert block.zebra is False


class TestStatBlock:
    """Tests pour la classe StatBlock."""

    def test_stat_block_default_values(self):
        """Test que les valeurs par défaut sont correctes."""
        block = StatBlock()
        assert block.col_span == 12
        assert block.label == ""
        assert block.value == 0
        assert block.unit == ""
        assert block.delta is None
        assert block.value_format == "{:,.0f}"

    def test_stat_block_custom_values(self):
        """Test que les valeurs personnalisées sont appliquées."""
        block = StatBlock(
            col_span=4,
            label="Ventes",
            value=12000,
            unit="€",
            delta=8.2,
            value_format="{:,.2f}",
        )
        assert block.col_span == 4
        assert block.label == "Ventes"
        assert block.value == 12000
        assert block.unit == "€"
        assert block.delta == 8.2
        assert block.value_format == "{:,.2f}"


class TestCalcBlock:
    """Tests pour la classe CalcBlock."""

    def test_calc_block_default_values(self):
        """Test que les valeurs par défaut sont correctes."""
        block = CalcBlock()
        assert block.col_span == 12
        assert block.label == ""
        assert block.data == []
        assert block.agg == "sum"
        assert block.unit == ""
        assert block.value_format == "{:,.2f}"
        assert block.transform is None

    def test_calc_block_custom_values(self):
        """Test que les valeurs personnalisées sont appliquées."""
        block = CalcBlock(
            col_span=4,
            label="Moyenne",
            data=[10, 20, 30],
            agg="mean",
            unit="€",
            value_format="{:,.0f}",
            transform=lambda x: x * 1.2,
        )
        assert block.col_span == 4
        assert block.label == "Moyenne"
        assert block.data == [10, 20, 30]
        assert block.agg == "mean"
        assert block.unit == "€"
        assert block.value_format == "{:,.0f}"
        assert block.transform is not None


class TestChartBlock:
    """Tests pour la classe ChartBlock."""

    def test_chart_block_default_values(self):
        """Test que les valeurs par défaut sont correctes."""
        block = ChartBlock()
        assert block.col_span == 12
        assert block.chart_type == "bar"
        assert block.categories == []
        assert block.series == {}
        assert block.colors is None
        assert block.show_legend is True
        assert block.show_values is False
        assert block.height_mm == 70.0

    def test_chart_block_custom_values(self):
        """Test que les valeurs personnalisées sont appliquées."""
        block = ChartBlock(
            col_span=8,
            chart_type="line",
            categories=["Jan", "Fev", "Mar"],
            series={"CA": [10, 12, 9]},
            show_legend=False,
            show_values=True,
            height_mm=50.0,
        )
        assert block.col_span == 8
        assert block.chart_type == "line"
        assert block.categories == ["Jan", "Fev", "Mar"]
        assert block.series == {"CA": [10, 12, 9]}
        assert block.show_legend is False
        assert block.show_values is True
        assert block.height_mm == 50.0


class TestSpacerBlock:
    """Tests pour la classe SpacerBlock."""

    def test_spacer_block_default_values(self):
        """Test que les valeurs par défaut sont correctes."""
        block = SpacerBlock()
        assert block.col_span == 12
        assert block.height_mm == 6.0

    def test_spacer_block_custom_values(self):
        """Test que les valeurs personnalisées sont appliquées."""
        block = SpacerBlock(col_span=6, height_mm=10.0)
        assert block.col_span == 6
        assert block.height_mm == 10.0


class TestReportSpec:
    """Tests pour la classe ReportSpec."""

    def test_report_spec_creation(self, sample_theme, sample_grid):
        """Test la création d'une spécification de rapport."""
        spec = ReportSpec(
            title="Rapport de test",
            subtitle="Sous-titre",
            author="Auteur",
            theme=sample_theme,
            grid=sample_grid,
        )
        assert spec.title == "Rapport de test"
        assert spec.subtitle == "Sous-titre"
        assert spec.author == "Auteur"
        assert spec.theme == sample_theme
        assert spec.grid == sample_grid
        assert spec.blocks == []

    def test_report_spec_add_block(self, sample_spec):
        """Test l'ajout de blocs à la spécification."""
        block = TextBlock(col_span=12, content="Test")
        result = sample_spec.add(block)
        assert len(sample_spec.blocks) == 1
        assert sample_spec.blocks[0] == block
        # Test que add retourne self pour le chaînage
        assert result is sample_spec

    def test_report_spec_add_multiple_blocks(self, sample_spec, sample_blocks):
        """Test l'ajout de plusieurs blocs."""
        for block in sample_blocks:
            sample_spec.add(block)
        assert len(sample_spec.blocks) == len(sample_blocks)
