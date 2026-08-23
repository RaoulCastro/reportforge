# Tests reportforge

Ce répertoire contient les tests unitaires et d'intégration pour la bibliothèque reportforge.

## Structure des tests

```
tests/
├── __init__.py
├── conftest.py              # Fixtures communes pytest
├── test_spec.py             # Tests pour spec.py (Theme, GridConfig, Blocks)
├── test_aggregate.py        # Tests pour aggregate.py
├── test_layout.py           # Tests pour layout.py
├── test_connectors_base.py  # Tests pour connectors/base.py (RecordSet)
├── test_connectors_csv.py   # Tests pour CSVConnector
├── test_connectors_sql.py   # Tests pour SQLConnector
├── test_connectors_api.py   # Tests pour APIConnector
└── test_report_generation.py # Tests de génération de rapport (intégration)
```

## Installation des dépendances

```bash
pip install -r requirements.txt
```

## Lancer les tests

### Lancer tous les tests
```bash
pytest
```

### Lancer les tests avec détails
```bash
pytest -v
```

### Lancer un fichier de tests spécifique
```bash
pytest tests/test_spec.py
```

### Lancer une classe de tests spécifique
```bash
pytest tests/test_spec.py::TestTheme
```

### Lancer un test spécifique
```bash
pytest tests/test_spec.py::TestTheme::test_theme_default_values
```

### Lancer les tests avec couverture de code
```bash
pytest --cov=reportforge --cov-report=html
```

### Lancer les tests en mode parallèle (plus rapide)
```bash
pytest -n auto
```
(Nécessite `pytest-xdist`: `pip install pytest-xdist`)

## Fixtures disponibles

Les fixtures sont définies dans `conftest.py` :

- `sample_theme` : Thème de test
- `sample_grid` : Grille de test
- `sample_spec` : Spécification de rapport de test
- `sample_blocks` : Blocs de test variés
- `temp_dir` : Répertoire temporaire pour les fichiers de test
- `sample_csv_file` : Fichier CSV de test
- `sample_records` : Données de test sous forme de liste de dict

## Types de tests

### Tests unitaires
- `test_spec.py` : Teste les classes de données (Theme, GridConfig, BlockStyle, Blocks)
- `test_aggregate.py` : Teste les fonctions d'agrégation
- `test_layout.py` : Teste l'algorithme de bin packing
- `test_connectors_base.py` : Teste RecordSet et les fonctions utilitaires

### Tests des connecteurs
- `test_connectors_csv.py` : Teste la lecture de fichiers CSV
- `test_connectors_sql.py` : Teste les connexions SQL (SQLite, DB-API, SQLAlchemy)
- `test_connectors_api.py` : Teste les requêtes HTTP vers des APIs

### Tests d'intégration
- `test_report_generation.py` : Teste la génération complète de rapports dans tous les formats (PDF, HTML, DOCX, XLSX)

## Couverture de code

Les tests couvrent :
- ✅ Toutes les classes de données dans `spec.py`
- ✅ Toutes les fonctions d'agrégation dans `aggregate.py`
- ✅ L'algorithme de layout dans `layout.py`
- ✅ RecordSet et les fonctions utilitaires dans `connectors/base.py`
- ✅ Les trois connecteurs (CSV, SQL, API)
- ✅ La génération de rapports dans les 4 formats
- ✅ Les différents types de blocs (Text, Table, Stat, Calc, Chart, Spacer)
- ✅ Les différents types de graphiques (bar, barh, line, area, pie)
- ✅ Les différentes fonctions d'agrégation (sum, mean, median, min, max, count)

## Notes

- Les tests d'API utilisent des serveurs HTTP temporaires sur localhost
- Les tests SQL utilisent des bases SQLite temporaires
- Les tests de génération créent des fichiers dans un répertoire temporaire
- Les tests sont indépendants et peuvent être lancés dans n'importe quel ordre
