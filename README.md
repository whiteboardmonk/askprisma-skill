# askprisma — Claude Code Data Analysis Skill

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-skill-blue)](https://github.com/anthropics/claude-code)

Business data analysis skill for Claude Code. Turns raw data into actionable business intelligence — from CSV exploration to professional PDF reports.

---

## What It Does

`/askprisma` runs a structured 5-phase analysis workflow:

1. **Data Discovery** — profiles all data files or SQL tables (row counts, types, nulls, cardinality, statistics)
2. **Analysis Planning** — presents a numbered plan tailored to your data and question; waits for approval
3. **Iterative Execution** — writes and runs Python code task by task, fixing errors automatically
4. **Business Synthesis** — translates findings into plain language with specific numbers and "so what" implications
5. **PDF Report Generation** — optionally generates a professional PDF in executive summary, comprehensive, or slide format

---

## Installation

### Quickest: npx (installs for all detected agents)

```bash
npx askprisma-skill
```

This automatically installs the skill for every AI coding agent detected on your machine:

| Tool | Install Path |
|---|---|
| Claude Code / cowork | `~/.claude/skills/askprisma/` |
| Gemini CLI | `~/.gemini/extensions/askprisma/` |
| Codex CLI | `~/.codex/skills/askprisma/` |
| OpenCode | `~/.config/opencode/skills/askprisma/` |

### Via the skills CLI (Vercel)

```bash
npx skills add askprisma-skill
```

### Manual symlink (Claude Code only)

```bash
ln -s $(npx --yes askprisma-skill --print-dir) ~/.claude/skills/askprisma
```

### Local dev / from source

```bash
git clone https://github.com/whiteboardmonk/askprisma-skill
node askprisma-skill/bin/install.js
```

---

## Usage

### Basic analysis
```
/askprisma "What are the main trends in sales_data.csv?"
```

### SQL database
```
/askprisma "Analyze customer retention using postgresql://user:pass@host/db"
```

### With report
```
/askprisma "Segment our customers and generate an executive summary PDF"
```

After analysis completes, Claude will ask if you want a PDF. Choose from:
- **Executive Summary** — 1-2 pages for leadership
- **Comprehensive Report** — full analysis with methodology
- **Slide Presentation** — visual PDF in 16:9 format

---

## Output

All artifacts are saved to `./askprisma-outputs/` in your working directory:
- `*.png` — charts and visualizations
- `*.csv` — intermediate data tables
- `report_[style]_[YYMMDDHHMM].pdf` — PDF reports

---

## Requirements

Install Python dependencies:

```bash
pip install -r requirements.txt
```

Or install individually:
```bash
pip install pandas numpy matplotlib seaborn scipy scikit-learn statsmodels openpyxl reportlab Pillow
```

---

## File Structure

```
askprisma-skill/
├── bin/
│   └── install.js                   # npx cross-platform installer
├── .claude-plugin/
│   └── plugin.json                  # Claude plugin manifest
├── skills/
│   └── askprisma/
│       ├── SKILL.md                 # Skill instructions for Claude
│       ├── references/
│       │   ├── coding-patterns.md   # Python coding conventions
│       │   ├── business-translation.md  # Technical-to-business translation guide
│       │   └── report-styles.md     # PDF report JSON schemas
│       └── scripts/
│           └── generate_report.py   # PDF generator (standalone CLI)
├── gemini-extension.json            # Gemini CLI extension manifest
├── package.json                     # npm package definition
├── LICENSE
├── README.md
├── CHANGELOG.md
└── requirements.txt
```

---

## Local Development

Test the skill locally without installing:

```bash
claude --plugin-dir /path/to/askprisma-skill
```

Test the PDF generator standalone:

```bash
python skills/askprisma/scripts/generate_report.py \
  --input /tmp/test_report.json \
  --output /tmp/test_output.pdf \
  --charts-dir /tmp
```

---

## License

MIT — see [LICENSE](LICENSE).
