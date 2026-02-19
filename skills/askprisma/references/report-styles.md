# AskPrisma Report Styles

Three PDF report formats available via `generate_report.py`. Build the JSON structure below, save to `./askprisma-outputs/report_input.json`, then run the script.

## Invocation

```bash
python [path-to]/generate_report.py \
  --input ./askprisma-outputs/report_input.json \
  --output ./askprisma-outputs/report_summary_2602191430.pdf \
  --charts-dir ./askprisma-outputs/
```

Output filename convention: `report_[style]_[YYMMDDHHMM].pdf`

## Style 1: Executive Summary

1-2 page overview for C-suite. Key metrics, findings, one primary chart, recommendations.

```json
{
  "style": "summary",
  "title": "Executive Summary: [Clear Business-Focused Title]",
  "key_metrics": [
    {
      "label": "Revenue Impact",
      "value": "$2.3M",
      "insight": "Outpacing market growth by 3x"
    }
  ],
  "executive_summary": "[1-2 paragraphs: why this matters NOW, key discovery in concrete terms, business impact, clear next steps. Must be specific with numbers.]",
  "key_findings": [
    "Discovery stated as business fact with numbers",
    "Another key insight with specific percentages",
    "Strategic implication with quantified impact"
  ],
  "primary_chart": {
    "filename": "most_impactful_chart.png",
    "observation": "What business leaders should see in this chart and why it matters for strategy"
  },
  "recommendations": [
    "Immediate action with expected outcome",
    "Strategic initiative with timeline",
    "Risk mitigation step"
  ],
  "tables": [
    {
      "ref": "Table 1",
      "title": "Business Impact Summary",
      "headers": ["Metric", "Current", "Potential", "Impact"],
      "rows": [
        ["Revenue", "$10M", "$12.3M", "+23%"],
        ["Margin", "15%", "19%", "+4 pts"]
      ],
      "observation": "Key takeaway from this data in business terms"
    }
  ]
}
```

**Notes:**
- `tables` is optional — include only if tabular data supports the narrative
- `key_metrics`: 2-4 cards with the most important numbers
- `primary_chart`: the single most impactful visualization

## Style 2: Comprehensive Report

Detailed business analysis with multiple sections, charts, and tables.

```json
{
  "style": "comprehensive",
  "title": "Business Analysis: [Topic Focused on Outcome]",
  "abstract": "[One paragraph: business challenge, key findings in numbers, main opportunity, recommendations preview]",
  "sections": [
    {
      "title": "1. Business Situation",
      "content": "[Narrative: market context, what triggered analysis, opportunity/challenge in concrete terms. Reference figures: 'As shown in Figure 1.1...']",
      "figures": [
        {
          "ref": "Figure 1.1",
          "filename": "market_overview.png",
          "caption": "Current market position — growth opportunity in segment X",
          "placement": "after_section"
        }
      ],
      "tables": [
        {
          "ref": "Table 1.1",
          "title": "Competitive Landscape",
          "headers": ["Competitor", "Market Share", "Growth Rate"],
          "rows": [["Company A", "35%", "12%"]],
          "placement": "after_section"
        }
      ]
    },
    {
      "title": "2. Key Discoveries",
      "content": "[Findings as business story. For each insight: what we found, WHY it matters, impact on revenue/costs. Use specific numbers. Reference charts.]",
      "figures": [
        {
          "ref": "Figure 2.1",
          "filename": "key_insight_chart.png",
          "caption": "The breakthrough pattern — segment X shows 3x higher profitability",
          "placement": "after_section"
        }
      ]
    },
    {
      "title": "3. Strategic Recommendations",
      "content": "Transform insights into action:",
      "bullet_list": [
        "<b>Immediate Priority:</b> [Action] — Expected [outcome with numbers]",
        "<b>Q1 Initiative:</b> [Action plan] — Targeting [quantified impact]",
        "<b>Q2 Focus:</b> [Strategic move] — Projected [improvement]",
        "<b>Long-term Strategy:</b> [Vision] — Building toward [measurable goal]"
      ],
      "tables": [
        {
          "ref": "Table 3.1",
          "title": "Implementation Roadmap",
          "headers": ["Initiative", "Q1", "Q2", "Expected Impact"],
          "rows": [["Pricing Strategy", "Pilot top 10", "Full rollout", "$2.3M"]],
          "placement": "after_section"
        }
      ]
    },
    {
      "title": "4. Risks and Mitigation",
      "content": "Key risks to monitor:",
      "bullet_list": [
        "<b>Risk 1:</b> [Risk] — Impact: [consequence]. Mitigation: [action plan]",
        "<b>Risk 2:</b> [Risk] — Impact: [consequence]. Mitigation: [action plan]"
      ]
    }
  ]
}
```

**Notes:**
- Sections can be added/removed based on what the analysis supports
- Include ALL generated charts — each tells part of the story
- `figures` and `tables` are optional per section
- `placement`: "after_section" (default) or "inline"

## Style 3: Slide Presentation

Visual-focused format, 5-8 slides delivered as PDF. 16:9 aspect ratio.

```json
{
  "style": "slides",
  "title": "Analysis Results",
  "slides": [
    {
      "type": "title_slide",
      "headline": "Key Business Impact Statement",
      "tagline": "Supporting context or methodology"
    },
    {
      "type": "metrics_cards",
      "title": "Performance Overview",
      "cards": [
        {"label": "Revenue", "value": "$X.XM", "change": "+15%", "trend": "up"},
        {"label": "Growth", "value": "23%", "change": "+5pts", "trend": "up"}
      ]
    },
    {
      "type": "chart_observation",
      "title": "Key Finding Title",
      "chart": {
        "filename": "trend_chart.png",
        "observation": "Specific insight from this visualization"
      }
    },
    {
      "type": "title_bullets",
      "title": "Recommendations",
      "bullets": ["Action 1 with expected outcome", "Action 2 with timeline"]
    },
    {
      "type": "title_bullets",
      "title": "Risks and Mitigation",
      "bullets": ["Risk 1 and mitigation approach", "Risk 2 and contingency"]
    }
  ]
}
```

**Available slide types:**
- `title_slide`: headline + tagline
- `metrics_cards`: 2-4 metric cards with trends
- `chart_observation`: chart image + business observation
- `chart_narrative`: chart image + longer narrative text
- `title_bullets`: title + bullet point list
- `table_slide`: title + data table
- `insight`: highlighted single insight with supporting text
- `comparison`: side-by-side comparison
- `recommendations`: action items with priorities

## Formatting Rules

All report content uses **HTML formatting**, not markdown:
- Bold: `<b>text</b>` (not `**text**`)
- Italic: `<i>text</i>` (not `*text*`)
- No backticks or markdown code blocks
- Escape special characters: `&` → `&amp;`, `<` → `&lt;` (except in HTML tags)
- Always close HTML tags properly

## Chart Filename Rules

- Use **filename only** (e.g., `"trend_chart.png"`), not full path
- The `--charts-dir` argument tells the script where to find charts
- All charts should be in `./askprisma-outputs/`

## Content Rules

1. Fill in ALL content fields with actual narrative — no placeholders
2. Include SPECIFIC numbers and findings from the analysis
3. Make every chart observation SPECIFIC to what the chart shows
4. Write for business leaders, not data scientists
5. Focus on decisions and actions, not just findings
6. Every chart needs a "so what" — business impact
7. Structure narrative as: Finding → Meaning → Action

## Business Writing Rules

- Start with impact, support with data — never the reverse
- Translate statistical patterns → business trends
- Translate data anomalies → opportunities or risks
- Translate correlations → business relationships
- Use active voice and concrete examples
- End each section with "therefore we should..."
- Make recommendations specific and measurable
