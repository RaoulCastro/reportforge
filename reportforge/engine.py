"""
reportforge.engine
===================
Point d'entree unique de la librairie.

    report = Report(spec)
    report.export("sortie.pdf")
    report.export("sortie.html")
    report.export("sortie.docx")
    report.export("sortie.xlsx")

Le format est deduit de l'extension (ou passe explicitement via
`fmt=`). Une seule ReportSpec suffit pour produire tous les formats :
c'est le moteur qui sait, pour chacun, comment traduire la grille et
les blocs dans les primitives natives du format cible.
"""

from __future__ import annotations
from pathlib import Path

from .spec import ReportSpec
from .render_pdf import render_pdf
from .render_html import render_html
from .render_docx import render_docx
from .render_xlsx import render_xlsx

_RENDERERS = {
    "pdf": render_pdf,
    "html": render_html,
    "htm": render_html,
    "docx": render_docx,
    "xlsx": render_xlsx,
}


class Report:
    def __init__(self, spec: ReportSpec):
        self.spec = spec

    def export(self, output_path: str, fmt: str | None = None) -> str:
        path = Path(output_path)
        fmt = (fmt or path.suffix.lstrip(".")).lower()
        if fmt not in _RENDERERS:
            raise ValueError(
                f"Format '{fmt}' non supporte. Formats disponibles : {sorted(_RENDERERS)}"
            )
        path.parent.mkdir(parents=True, exist_ok=True)
        return _RENDERERS[fmt](self.spec, str(path))

    def export_all(self, base_path_without_ext: str, formats: list[str] | None = None) -> dict[str, str]:
        formats = formats or list(_RENDERERS.keys())
        formats = [f for f in dict.fromkeys(formats) if f != "htm"]
        results = {}
        for fmt in formats:
            results[fmt] = self.export(f"{base_path_without_ext}.{fmt}", fmt=fmt)
        return results
