# Changelog

All notable changes to this project will be documented in this file.

## [1.0.0] — 2025-02-19

### Added
- 5-phase analysis workflow: data discovery, planning, execution, synthesis, report generation
- Data profiling for CSV, Excel, Parquet, and JSON files
- SQL database support via SQLAlchemy (read-only)
- Iterative code execution with automatic error fixing
- Business-language synthesis with the "Finding → Meaning → Action" framework
- PDF report generator (`generate_report.py`) supporting three styles:
  - Executive Summary (1-2 pages)
  - Comprehensive Report (multi-section with charts and tables)
  - Slide Presentation (16:9 PDF format)
- Reference guides: coding patterns, business translation, report styles
- Plugin manifest (`.claude-plugin/plugin.json`) for Claude Code plugin system
- MIT license
