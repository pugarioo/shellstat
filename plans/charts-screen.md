# Implementation Plan: charts-screen

**Branch:** `charts-screen`
**Module:** `app/screens/charts.py`
**Dependencies:** infrastructure, engine, app-shell

---

## Objective

Implement the Charts tab — terminal-based ASCII/Unicode data visualizations using plotext.

---

## `app/screens/charts.py` — ChartsScreen

### Class: `ChartsScreen(Screen)`

```python
class ChartsScreen(Screen):
    pass
```

### Layout

```
┌──────────────────────────────────────────────┐
│  Column: [Select column ▼]                   │
│  Chart: ○ Histogram ○ Bar ○ Line ○ Box ○ Scatter │
│  X-Axis: [Select col ▼]  (for scatter)       │
│  Bins: [────●────] 25                        │
├──────────────────────────────────────────────┤
│                                               │
│  ┌──────────────────────────────────────────┐ │
│  │                                          │ │
│  │         Age Distribution                 │ │
│  │   ████                                   │ │
│  │   ████  ████                             │ │
│  │   ████  ████  ████                       │ │
│  │   ████  ████  ████  ████                 │ │
│  │   ────────────────────────               │ │
│  │   20    30    40    50    60             │ │
│  │                                          │ │
│  └──────────────────────────────────────────┘ │
│                                               │
└──────────────────────────────────────────────┘
```

### Widgets

| Widget | Type | Purpose |
|--------|------|---------|
| `col_selector` | `Select` | Column picker for visualization |
| `chart_type` | `RadioSet` | Histogram / Bar / Line / Box-plot / Scatter |
| `x_col_selector` | `Select` | Second column picker (for scatter plots) |
| `bin_slider` | `Slider` | Histogram bins (range 5–50, default 20) |
| `chart_canvas` | `Static` | plotext-rendered chart as text |
| `title_label` | `Static` | Auto-generated chart title |

### Behavior

**`on_mount()`** / **`watch_df()`**
- Populate `col_selector` with all column names from `app.engine`
- Populate `x_col_selector` similarly (for scatter plots)
- Select first numeric column by default
- Show/hide `x_col_selector` and `bin_slider` based on chart type

**Chart type selection**
- `RadioSet` change → update visibility of controls
  - Histogram: show bin_slider, hide x_col_selector
  - Scatter: show x_col_selector, hide bin_slider
  - Bar/Line/Box: hide both extras
- Trigger re-render

**Rendering pipeline** (`render_chart()`)
1. Get selected column data from `app.engine.df`
2. Based on chart type, prepare data
3. Call appropriate plotext function
4. Render to string via `plt.build()`
5. Set `chart_canvas.update(rendered_string)`

**Histogram** (FR-07-02)
- Numeric column required
- Get bin count from slider
- `plt.hist(data, bins=n)`
- Title: `"{col} — Histogram"`

**Bar chart** (FR-07-03)
- Categorical column → value counts
- `plt.bar(categories, counts)`
- Title: `"{col} — Bar Chart (Frequency)"`

**Line chart** (FR-07-04)
- Numeric column, index-ordered
- `plt.plot(data)`
- Title: `"{col} — Line Chart"`

**Box-plot** (FR-07-05)
- Numeric column
- Compute min, Q1, median, Q3, max
- Draw ASCII box plot manually or via plotext
- Title: `"{col} — Box Plot"`

**Scatter plot** (FR-07-06)
- Two numeric columns selected
- `plt.scatter(x_data, y_data)`
- Title: `"{x_col} vs {y_col} — Scatter Plot"`

**Auto-resize** (FR-07-09)
- Handle `on_resize()` → re-render chart at new terminal size
- plotext auto-adjusts to canvas dimensions

### plotext Integration

```python
import plotext as plt

def render_histogram(self, col: str, bins: int) -> str:
    data = self.app.engine.df[col].dropna()
    plt.clear_figure()
    plt.hist(data, bins=bins)
    plt.title(f"{col} — Histogram")
    plt.xlabel(col)
    plt.ylabel("Frequency")
    return plt.build()  # returns string with ANSI codes
```

### Edge Cases

- No data loaded → show "Load a file first" message
- Selected column has no valid data (all null) → error message
- Scatter plot with < 2 numeric columns → hide X-axis selector
- Histogram on non-numeric column → show error, switch to bar
- Bar chart on numeric column → treat as categorical (value counts)
- Very large dataset (100k+ rows) → sample data for chart performance
- Terminal too small (< 80x24) → show resize warning
- plotext rendering error → fallback error message

---

## Tests

- Chart renders when column selected
- Histogram renders for numeric column
- Bar chart renders for categorical column
- Line chart renders for numeric column
- Box plot renders for numeric column
- Scatter plot renders with two columns
- Bin slider changes histogram resolution
- Chart type radio set switches chart types
- Auto-title shows column name and chart type
- Error state when no data loaded
- Chart re-renders on terminal resize
