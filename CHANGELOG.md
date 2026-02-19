# Changelog

All notable changes to this project will be documented in this file.

## [1.1.0] — 2026-02-19

### Added
- `bin/install.js`: cross-platform npx installer — copies skill to Claude Code, Gemini CLI, Codex CLI, and OpenCode in one command
- `gemini-extension.json`: Gemini CLI extension manifest for automatic discovery
- `agents.skills` field in `package.json` for `npx skills add whiteboardmonk/askprisma-skill` compatibility (Vercel skills ecosystem)
- `--print-dir` flag on installer for manual symlink workflows

### Changed
- README rewritten: multi-tool framing, npm/Gemini/Codex badges, cleaner usage examples, corrected install instructions
- Removed speculative "Via the skills CLI" placeholder; replaced with working `npx skills add` instructions
- Version bumped to 1.1.0 in `package.json` and `plugin.json`
- Fixed CHANGELOG date (was 2025, now 2026)

## [1.0.0] — 2026-02-19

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
