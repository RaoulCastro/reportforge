"""
Tests de génération de rapport (tests d'intégration).
"""
import pytest
from pathlib import Path
from reportforge import (
    ReportSpec, Theme, GridConfig, BlockStyle,
    TextBlock, TableBlock, StatBlock, CalcBlock, ChartBlock, SpacerBlock, Report,
)


class TestReportGeneration:
    """Tests pour la génération de rapports."""

    def test_report_creation(self, sample_spec):
        """Test la création d'un objet Report."""
        report = Report(sample_spec)
        assert report.spec == sample_spec

    def test_export_pdf(self, sample_spec, temp_dir):
        """Test l'export PDF."""
        sample_spec.add(TextBlock(col_span=12, level="heading", content="Test PDF"))
        sample_spec.add(StatBlock(col_span=4, label="Test", value=100))
        
        report = Report(sample_spec)
        output_path = temp_dir / "test.pdf"
        result = report.export(str(output_path))
        
        assert result == str(output_path)
        assert output_path.exists()
        assert output_path.stat().st_size > 0

    def test_export_html(self, sample_spec, temp_dir):
        """Test l'export HTML."""
        sample_spec.add(TextBlock(col_span=12, level="heading", content="Test HTML"))
        sample_spec.add(StatBlock(col_span=4, label="Test", value=100))
        
        report = Report(sample_spec)
        output_path = temp_dir / "test.html"
        result = report.export(str(output_path))
        
        assert result == str(output_path)
        assert output_path.exists()
        assert output_path.stat().st_size > 0
        
        # Vérifier que le contenu HTML est valide
        content = output_path.read_text(encoding="utf-8")
        assert "<!DOCTYPE html>" in content
        assert "<html" in content
        assert "</html>" in content

    def test_export_docx(self, sample_spec, temp_dir):
        """Test l'export DOCX."""
        sample_spec.add(TextBlock(col_span=12, level="heading", content="Test DOCX"))
        sample_spec.add(StatBlock(col_span=4, label="Test", value=100))
        
        report = Report(sample_spec)
        output_path = temp_dir / "test.docx"
        result = report.export(str(output_path))
        
        assert result == str(output_path)
        assert output_path.exists()
        assert output_path.stat().st_size > 0

    def test_export_xlsx(self, sample_spec, temp_dir):
        """Test l'export XLSX."""
        sample_spec.add(TextBlock(col_span=12, level="heading", content="Test XLSX"))
        sample_spec.add(StatBlock(col_span=4, label="Test", value=100))
        
        report = Report(sample_spec)
        output_path = temp_dir / "test.xlsx"
        result = report.export(str(output_path))
        
        assert result == str(output_path)
        assert output_path.exists()
        assert output_path.stat().st_size > 0

    def test_export_all(self, sample_spec, temp_dir):
        """Test l'export de tous les formats."""
        sample_spec.add(TextBlock(col_span=12, level="heading", content="Test All"))
        sample_spec.add(StatBlock(col_span=4, label="Test", value=100))
        
        report = Report(sample_spec)
        base_path = temp_dir / "test_all"
        results = report.export_all(str(base_path))
        
        assert "pdf" in results
        assert "html" in results
        assert "docx" in results
        assert "xlsx" in results
        
        # Vérifier que tous les fichiers existent
        for fmt, path in results.items():
            assert Path(path).exists()
            assert Path(path).stat().st_size > 0

    def test_export_all_custom_formats(self, sample_spec, temp_dir):
        """Test l'export avec des formats personnalisés."""
        sample_spec.add(TextBlock(col_span=12, content="Test"))
        
        report = Report(sample_spec)
        base_path = temp_dir / "test_custom"
        results = report.export_all(str(base_path), formats=["pdf", "html"])
        
        assert len(results) == 2
        assert "pdf" in results
        assert "html" in results
        assert "docx" not in results
        assert "xlsx" not in results

    def test_export_invalid_format(self, sample_spec, temp_dir):
        """Test l'export avec un format invalide."""
        report = Report(sample_spec)
        output_path = temp_dir / "test.invalid"
        
        with pytest.raises(ValueError, match="Format 'invalid' non supporte"):
            report.export(str(output_path))

    def test_export_creates_directory(self, sample_spec, temp_dir):
        """Test que l'export crée le répertoire parent si nécessaire."""
        sample_spec.add(TextBlock(col_span=12, content="Test"))
        
        report = Report(sample_spec)
        output_path = temp_dir / "subdir" / "test.pdf"
        
        result = report.export(str(output_path))
        assert result == str(output_path)
        assert output_path.exists()

    def test_complex_report(self, sample_spec, temp_dir):
        """Test un rapport complexe avec tous les types de blocs."""
        sample_spec.add(TextBlock(col_span=12, level="heading", content="Rapport Complet"))
        sample_spec.add(TextBlock(col_span=12, level="paragraph", 
                                   content="Ceci est un **paragraphe** avec du *markdown*."))
        
        sample_spec.add(StatBlock(col_span=3, label="Ventes", value=12000, delta=8.2))
        sample_spec.add(StatBlock(col_span=3, label="Clients", value=150, delta=5.1))
        sample_spec.add(CalcBlock(col_span=3, label="Moyenne", data=[10, 20, 30], agg="mean"))
        sample_spec.add(StatBlock(col_span=3, label="Taux", value=2.5, unit="%", delta=-0.3))
        
        sample_spec.add(ChartBlock(
            col_span=6,
            chart_type="bar",
            categories=["Jan", "Fev", "Mar"],
            series={"CA": [10, 12, 9]},
            title="Graphique test",
        ))
        
        sample_spec.add(TableBlock(
            col_span=6,
            title="Tableau test",
            headers=["Produit", "CA", "Unités"],
            rows=[["A", 100, 10], ["B", 200, 20]],
            col_align=["left", "right", "right"],
            number_format={1: "{:,.0f}", 2: "{:,.0f}"},
        ))
        
        sample_spec.add(SpacerBlock(col_span=12, height_mm=5))
        sample_spec.add(TextBlock(col_span=12, level="caption", content="Légende de test"))
        
        report = Report(sample_spec)
        output_path = temp_dir / "complex.pdf"
        result = report.export(str(output_path))
        
        assert result == str(output_path)
        assert output_path.exists()

    def test_custom_theme(self, temp_dir):
        """Test avec un thème personnalisé."""
        theme = Theme(
            primary="#FF0000",
            secondary="#00FF00",
            accent="#0000FF",
            font_family="Times",
            base_font_size=12,
        )
        grid = GridConfig(columns=8, col_gap_mm=2, row_gap_mm=3)
        
        spec = ReportSpec(
            title="Rapport thème custom",
            theme=theme,
            grid=grid,
        )
        spec.add(TextBlock(col_span=8, content="Test"))
        
        report = Report(spec)
        output_path = temp_dir / "custom_theme.pdf"
        result = report.export(str(output_path))
        
        assert result == str(output_path)
        assert output_path.exists()

    def test_block_style_override(self, sample_spec, temp_dir):
        """Test la surcharge de style par bloc."""
        custom_style = BlockStyle(
            background="#FFFF00",
            text_color="#FF0000",
            align="center",
            font_size=14,
            bold=True,
            border=False,
        )
        
        sample_spec.add(TextBlock(
            col_span=12,
            content="Test style custom",
            style=custom_style,
        ))
        
        report = Report(sample_spec)
        output_path = temp_dir / "style_override.pdf"
        result = report.export(str(output_path))
        
        assert result == str(output_path)
        assert output_path.exists()

    def test_empty_report(self, temp_dir):
        """Test un rapport vide (sans blocs)."""
        spec = ReportSpec(title="Rapport vide")
        report = Report(spec)
        output_path = temp_dir / "empty.pdf"
        
        result = report.export(str(output_path))
        assert result == str(output_path)
        assert output_path.exists()

    def test_report_with_chart_various_types(self, sample_spec, temp_dir):
        """Test différents types de graphiques."""
        chart_types = ["bar", "barh", "line", "area", "pie"]
        
        for chart_type in chart_types:
            spec = ReportSpec(title=f"Test {chart_type}")
            spec.add(ChartBlock(
                col_span=12,
                chart_type=chart_type,
                categories=["A", "B", "C"],
                series={"Valeur": [10, 20, 30]},
            ))
            
            report = Report(spec)
            output_path = temp_dir / f"chart_{chart_type}.pdf"
            result = report.export(str(output_path))
            
            assert result == str(output_path)
            assert output_path.exists()

    def test_report_with_calc_various_aggs(self, sample_spec, temp_dir):
        """Test différentes fonctions d'agrégation."""
        aggs = ["sum", "mean", "median", "min", "max", "count"]
        
        for agg in aggs:
            spec = ReportSpec(title=f"Test {agg}")
            spec.add(CalcBlock(
                col_span=12,
                label=f"Test {agg}",
                data=[10, 20, 30, 40, 50],
                agg=agg,
            ))
            
            report = Report(spec)
            output_path = temp_dir / f"calc_{agg}.pdf"
            result = report.export(str(output_path))
            
            assert result == str(output_path)
            assert output_path.exists()

    def test_report_with_table_zebra(self, sample_spec, temp_dir):
        """Test un tableau avec zébrage."""
        sample_spec.add(TableBlock(
            col_span=12,
            headers=["A", "B", "C"],
            rows=[[1, 2, 3], [4, 5, 6], [7, 8, 9]],
            zebra=True,
        ))
        
        report = Report(sample_spec)
        output_path = temp_dir / "table_zebra.pdf"
        result = report.export(str(output_path))
        
        assert result == str(output_path)
        assert output_path.exists()

    def test_report_with_table_no_zebra(self, sample_spec, temp_dir):
        """Test un tableau sans zébrage."""
        sample_spec.add(TableBlock(
            col_span=12,
            headers=["A", "B", "C"],
            rows=[[1, 2, 3], [4, 5, 6], [7, 8, 9]],
            zebra=False,
        ))
        
        report = Report(sample_spec)
        output_path = temp_dir / "table_no_zebra.pdf"
        result = report.export(str(output_path))
        
        assert result == str(output_path)
        assert output_path.exists()

    def test_report_with_custom_grid(self, temp_dir):
        """Test avec une grille personnalisée."""
        grid = GridConfig(columns=6, col_gap_mm=3, row_gap_mm=4)
        spec = ReportSpec(title="Grille custom", grid=grid)
        
        spec.add(TextBlock(col_span=3, content="Bloc 1"))
        spec.add(TextBlock(col_span=3, content="Bloc 2"))
        spec.add(TextBlock(col_span=6, content="Bloc plein"))
        
        report = Report(spec)
        output_path = temp_dir / "custom_grid.pdf"
        result = report.export(str(output_path))
        
        assert result == str(output_path)
        assert output_path.exists()
