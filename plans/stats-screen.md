# Implementation Plan: stats-screen

**Branch:** `stats-screen`
**Module:** `app/screens/stats.py`
**Dependencies:** infrastructure, engine, app-shell

---

## Objective

Implement the Statistics tab — showing summary statistics, missing values, data types, correlation matrix, and value counts.

---

## `app/screens/stats.py` — StatsScreen

### Class: `StatsScreen(Screen)`

```python
class StatsScreen(Screen):
    BINDINGS = [
        ("ctrl+e", "export_stats", "Export Stats"),
    ]
```

### Layout

```
┌──────────────────────────────────────────────┐
│  ┌─── Summary Statistics ──────────────────┐ │
│  │          count  mean   std   min   25%  │ │
│  │  Age     1000   35.2   12.1  18    25   │ │
│  │  Salary  1000   52000  15000 25000 40000│ │
│  └──────────────────────────────────────────┘ │
│                                               │
│  ┌─── Missing Values ───────────────────────┐ │
│  │  Column    │ Null Count │ Null %         │ │
│  │  Age       │ 0          │ 0.0%           │ │
│  │  City      │ 23         │ 2.3%           │ │
│  └──────────────────────────────────────────┘ │
│                                               │
│  ┌─── Data Types ───────────────────────────┐ │
│  │  Column    │ Dtype      │ Unique Count   │ │
│  │  Name      │ str        │ 850            │ │
│  │  Age       │ int64      │ 72             │ │
│  └──────────────────────────────────────────┘ │
│                                               │
│  ┌─── Correlation Matrix ───────────────────┐ │
│  │         Age  Salary  Experience          │ │
│  │  Age    1.0   0.45     0.89              │ │
│  │  Salary 0.45  1.0      0.32              │ │
│  │  Exp.   0.89  0.32     1.0               │ │
│  └──────────────────────────────────────────┘ │
│                                               │
│  ┌─── Value Counts ── [Age ▼] ─────────────┐ │
│  │  25: 150                                 │ │
│  │  30: 120                                 │ │
│  │  35: 100                                 │ │
│  └──────────────────────────────────────────┘ │
│                                               │
│  [Export Stats to CSV]                        │
└──────────────────────────────────────────────┘
```

### Widgets

| Widget | Type | Purpose |
|--------|------|---------|
| `desc_table` | `DataTable` | `df.describe(include='all')` output |
| `missing_table` | `DataTable` | Missing values per column |
| `dtypes_table` | `DataTable` | Column dtypes and unique counts |
| `corr_table` | `DataTable` | Correlation matrix with colored cells |
| `vc_column_select` | `Select` | Column picker for value counts |
| `vc_table` | `DataTable` | Top 10 frequent values |
| `export_button` | `Button` | Export statistics to CSV |

### Sub-panels

**1. Summary Statistics Table**
- Title: "Summary Statistics"
- Use `app.engine.describe()` which returns `df.describe(include='all')`
- Transpose for readability (columns → rows)
- Round all values to 4dp
- Show only non-empty columns from the describe output

**2. Missing Values Table**
- Title: "Missing Values"
- Use `app.engine.missing_values()`
- Three columns: Column, Null Count, Null %
- Highlight rows with > 5% nulls in warning color
- Highlight rows with > 20% nulls in error color

**3. Data Types Table**
- Title: "Data Types"
- Use `app.engine.dtypes_info()`
- Three columns: Column, Dtype, Unique Count
- Format dtype with `infer_dtype_label()` from utils

**4. Correlation Matrix**
- Title: "Correlation Matrix"
- Use `app.engine.correlation()`
- Color-code cells:
  - `r > 0.7` → blue text/bg
  - `r < -0.7` → red text/bg
  - Otherwise → neutral
- If < 2 numeric columns, show "Insufficient numeric columns" message

**5. Value Counts**
- Dropdown (`Select`) listing all columns
- On selection, show top 10 most frequent values via `app.engine.value_counts(col)`
- Display as two-column table: Value, Count

**Export (action_export_stats)**
- Build a combined stats DataFrame
- Use `DirectoryTree` modal to select save directory
- `app.engine.export_csv()` with the stats data
- Show success/error notification

### Refresh

- `on_mount()` and `watch_df()` → rebuild all four panels
- Use Textual `worker` for async computation (NFR-02: < 3s for 500k rows)

### Edge Cases

- No data loaded → show "Load a file first" in all panels
- All columns are non-numeric → correlation shows "No numeric columns"
- All columns are numeric → missing values table shows all 0%
- Value counts on column with 100% unique values → show all as 1-count
- Export with no data → disable button
- Correlation matrix very wide (> 20 columns) → horizontal scroll
- All values NaN → handle gracefully

---

## Tests

- Summary statistics table shows correct values
- Missing values table shows correct counts
- Data types table shows correct dtypes
- Correlation matrix color-coded correctly
- Value counts updates on column selection
- Export triggers file save
- Empty state when no DataFrame loaded
- All values rounded to 4dp
