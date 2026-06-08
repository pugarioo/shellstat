# Implementation Plan: data-screen

**Branch:** `data-screen`
**Module:** `app/screens/data.py`
**Dependencies:** infrastructure, engine, app-shell, home-screen

---

## Objective

Implement the Data tab — an interactive scrollable, sortable, filterable data table for inspecting the loaded DataFrame.

---

## `app/screens/data.py` — DataScreen

### Class: `DataScreen(Screen)`

```python
class DataScreen(Screen):
    BINDINGS = [
        ("slash", "focus_filter", "Filter"),
        ("ctrl+l", "focus_filter", "Filter"),
        ("escape", "clear_filter", "Clear Filter"),
        ("ctrl+f", "search_column", "Search Column"),
        ("ctrl+c", "copy_cell", "Copy Cell"),
    ]
```

### Layout

```
┌──────────────────────────────────────────────┐
│  Filter: [______________________________]    │
│  Matching: 1,000 / 10,000 rows  [Clear]      │
├──────────────────────────────────────────────┤
│                                               │
│  ┌────┬────────┬──────────┬──────────┬──────┐│
│  │ #  │ Name   │ Age      │ City     │ ...  ││
│  │    │ [str]  │ [int64]  │ [str]    │      ││
│  ├────┼────────┼──────────┼──────────┼──────┤│
│  │ 1  │ Alice  │ 30       │ Manila   │ ...  ││
│  │ 2  │ Bob    │ 25       │ Cebu     │ ...  ││
│  │ 3  │ Carol  │ ██       │ Manila   │ ...  ││
│  └────┴────────┴──────────┴──────────┴──────┘│
│                                               │
└──────────────────────────────────────────────┘
```

### Widgets

| Widget | Type | Purpose |
|--------|------|---------|
| `filter_input` | `Input` | Query expression input bar |
| `filter_info` | `Static` | Shows "X / Y rows matching" |
| `clear_button` | `Button` | Clear active filter |
| `data_table` | `DataTable` | Scrollable, sortable data display |
| `col_search_modal` | `ModalScreen` | Jump-to-column search |

### Behavior

**`on_mount()`** / **`watch_df()`**
- Rebuild `data_table` from the current `app.engine.df`
- Clear any active filter
- Reset filter UI

**Building the DataTable**
- Add a frozen first column for row numbers (1-indexed)
- For each column: add column with label `"Name [dtype]"` (e.g. `"Age [int64]"`)
- Populate all rows from `_df`
- Style null cells: `background: #8B0000` (muted red) regardless of theme

**Sorting (click column header)**
- First click → sort ascending
- Second click → sort descending
- Third click → remove sort (original order)
- Sort the underlying data or use DataTable's built-in sort

**Filtering (`action_focus_filter`)**
- `/` or `Ctrl+L` focuses `filter_input`
- As user types:
  - Debounce ~300ms
  - Try `app.engine.filter(expr)`
  - If valid: update `data_table` with filtered results
  - If invalid: show error styling on input
- `filter_info` updates: `"1,234 / 10,000 rows matching"`
- **Security:** Only `df.query()` syntax — no `eval()` or `exec()`

**Clear filter (`action_clear_filter`)**
- `Escape` or click [Clear]
- Restore full dataset in `data_table`
- Clear `filter_input` text

**Column search (`action_search_column`)**
- `Ctrl+F` opens a modal with `Input` widget
- As user types, scroll `data_table` to first matching column
- Close on Escape or Enter

**Copy cell (`action_copy_cell`)**
- `Ctrl+C` on a selected cell
- Copy cell value to clipboard via `app.copy_to_clipboard()`

**Refresh on theme change**
- Null cell styling should persist across theme toggles

### Edge Cases

- No data loaded → show "No data loaded" message
- Filter expression with syntax error → highlight input red, don't crash
- Filter returns 0 rows → show "0 / N rows matching"
- Column has all null values → all cells highlighted red
- Very wide table → horizontal scroll works
- Filter on non-existent column → error notification
- Sort on column with mixed types → don't crash, show warning
- Ctrl+C when no cell selected → no-op

---

## Tests

- DataTable populates with correct column count and row count
- Column headers show `"Name [dtype]"` format
- Sort asc/desc on click
- Filter bar filters rows
- Clear filter restores all rows
- Filter with syntax error shows error state
- Null cells highlighted red
- Column search scrolls to column
- Copy cell copies correct value
- Empty state shown when no DataFrame loaded
