# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial version of reportforge
- Multi-format report generation (PDF, HTML, DOCX, XLSX)
- Declarative report specification with ReportSpec
- Theme and grid configuration system
- Block types: TextBlock, TableBlock, StatBlock, CalcBlock, ChartBlock, SpacerBlock
- BlockStyle for per-block customization
- Shared layout algorithm (bin packing)
- Chart rendering via matplotlib (PNG images reused across formats)
- Data connectors: CSV, SQL, API
- RecordSet with transformation methods (filter, select, sort, limit, group_by)
- Conversion from RecordSet to report blocks
- Centralized aggregation functions (sum, mean, median, min, max, count)
- Comprehensive test suite
- pyproject.toml with dependency ranges
- GitHub Actions CI/CD workflows
- Multi-platform wheel builds with cibuildwheel

## [0.1.0] - 2024-08-23

### Added
- Initial release
