# AskPrisma Coding Patterns

Python coding conventions for data analysis. Follow these patterns for all code written during analysis.

## Setup — Always Start With This

Every Python script should begin with pandas display configuration to prevent output truncation:

```python
import pandas as pd
import numpy as np

pd.set_option('display.max_rows', 100)
pd.set_option('display.max_columns', 20)
pd.set_option('display.width', 120)
pd.set_option('display.max_colwidth', 50)
```

## Data Source Discovery

### Local Files

Scan the working directory for data files:

```python
import os
import glob

data_files = []
for ext in ['*.csv', '*.xlsx', '*.xls', '*.parquet', '*.json']:
    data_files.extend(glob.glob(ext))
    data_files.extend(glob.glob(f'data/{ext}'))

for f in data_files:
    print(f"Found: {f} ({os.path.getsize(f) / 1024:.1f} KB)")
```

**Loading conventions:**
- CSV: `pd.read_csv(filepath)`
- Excel: `pd.read_excel(filepath, sheet_name=None)` to get all sheets as dict
- Parquet: `pd.read_parquet(filepath)`
- JSON: `pd.read_json(filepath)`

### SQL Databases

When a connection string is provided:

```python
from sqlalchemy import create_engine, inspect

engine = create_engine(connection_string)
inspector = inspect(engine)

# List all tables
tables = inspector.get_table_names()
print(f"Tables ({len(tables)}): {tables}")

# Describe a table
for table in tables[:10]:
    columns = inspector.get_columns(table)
    print(f"\n{table}:")
    for col in columns:
        print(f"  {col['name']}: {col['type']}")

# Sample a table (READ-ONLY)
df = pd.read_sql(f"SELECT * FROM {table} LIMIT 5", engine)

# Execute a query (READ-ONLY — SELECT only)
df = pd.read_sql("SELECT col1, col2 FROM table WHERE condition", engine)
```

**SQL Safety Rules:**
- Only SELECT queries are allowed
- Never execute: INSERT, UPDATE, DELETE, CREATE, DROP, ALTER, TRUNCATE, REPLACE, MERGE
- No multiple statements (no semicolons except at the end)
- Query must start with SELECT, WITH, or EXPLAIN

## Data Profiling Pattern

For comprehensive data exploration, report only facts:

```python
def profile_dataframe(df, name="DataFrame"):
    print(f"\n{'='*60}")
    print(f"PROFILE: {name}")
    print(f"{'='*60}")
    print(f"Shape: {df.shape[0]} rows x {df.shape[1]} columns")
    print(f"\nColumn Types:")
    print(df.dtypes.value_counts())
    print(f"\nNull Counts:")
    nulls = df.isnull().sum()
    nulls_pct = (nulls / len(df) * 100).round(2)
    null_df = pd.DataFrame({'nulls': nulls, 'pct': nulls_pct})
    print(null_df[null_df['nulls'] > 0])
    print(f"\nCardinality:")
    for col in df.columns:
        n_unique = df[col].nunique()
        print(f"  {col}: {n_unique} unique values", end="")
        if n_unique < 10:
            print(f" -> {df[col].unique().tolist()}")
        else:
            print()
    print(f"\nNumeric Summary:")
    print(df.describe())
    # Date columns
    date_cols = df.select_dtypes(include=['datetime64']).columns
    for col in date_cols:
        print(f"\n{col}: {df[col].min()} to {df[col].max()}")
```

**What to profile:**
- Exact row and column counts
- Data types per column
- Null counts and percentages
- Cardinality of every column (unique value counts)
- Statistical properties for numeric columns (mean, std, min, max, skewness)
- Date ranges and frequency for temporal columns
- Value distributions for low-cardinality categorical columns

**What NOT to include in profiling:**
- Analytical suggestions or interpretations
- Recommended approaches
- Business insights — only raw facts

## DataFrame Display Rules

Size-aware display to prevent output overflow:

- **100 rows or fewer**: `print(df)` — show everything
- **Larger DataFrames**:
  ```python
  print(f"Shape: {df.shape}")
  print(df.head(50))
  print(df.describe())
  print(df.info())
  ```

## Visualization Standards

Use **Seaborn and Matplotlib** for all visualizations.

**Rules:**
- One insight per chart — don't overload
- Save every chart as PNG to `./askprisma-outputs/`
- Use descriptive filenames: `revenue_trend.png`, `customer_segments.png`
- Use `plt.tight_layout()` before saving
- Close figures after saving: `plt.close()`

**Standard chart setup:**

```python
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")
fig, ax = plt.subplots(figsize=(12, 6))

# ... your plot code ...

plt.title("Clear Descriptive Title", fontsize=14, fontweight='bold')
plt.xlabel("X Axis Label")
plt.ylabel("Y Axis Label")
plt.tight_layout()
plt.savefig('./askprisma-outputs/chart_name.png', dpi=150, bbox_inches='tight')
plt.close()
print("Saved: ./askprisma-outputs/chart_name.png")
```

### Chart Metadata

After saving each chart, print structured metadata for synthesis:

```python
import json

chart_analysis = {
    "chart_file": "./askprisma-outputs/revenue_trend.png",
    "chart_type": "line",  # line, bar, scatter, heatmap, box, histogram, pie
    "data_dimensions": {"rows": 100, "series": 3},
    "axes": {"x": "Date", "y": "Revenue ($)"},
    "data_summary": {
        "series_name": {
            "min": value, "max": value,
            "mean": value, "std": value
        }
    },
    "date_range": {"start": "2024-01-01", "end": "2024-12-31"},  # if temporal
    "categories": ["A", "B", "C"]  # if categorical
}
print(f"\n=== Chart Analysis ({chart_analysis['chart_file']}) ===")
print(json.dumps(chart_analysis, indent=2, default=str))
print("=" * 50)
```

This metadata enables accurate business synthesis of visual findings.

## Output Conventions

- **Charts**: PNG files in `./askprisma-outputs/`
- **Data**: CSV files in `./askprisma-outputs/` for intermediate results
- **Reports**: PDF files in `./askprisma-outputs/` (generated by report script)

## Error Handling

- If a library is missing: `pip install library_name` then re-run
- If a file is not found: list available files and report which are missing
- If SQL query fails: check connection, simplify query, report the error
- If a visualization fails: try a simpler chart type, report what went wrong

## Common Library Reference

Typically available: pandas, numpy, scipy, matplotlib, seaborn, scikit-learn, statsmodels, openpyxl, altair, bokeh. Install others with pip as needed.
