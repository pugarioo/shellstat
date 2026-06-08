# Implementation Plan: clean-screen

**Branch:** `clean-screen`
**Module:** `app/screens/clean.py`
**Dependencies:** infrastructure, engine, app-shell

---

## Objective

Implement the Clean tab — interactive data cleaning operations: column removal, null handling, type casting, renaming, deduplication, undo, and export.

---

## `app/screens/clean.py` — CleanScreen

### Class: `CleanScreen(Screen)`

```python
class CleanScreen(Screen):
    BINDINGS = [
        ("ctrl+z", "undo", "Undo"),
        ("ctrl+e", "export_clean", "Export"),
    ]
```

### Layout

```
┌──────────────────────────────────────────────┐
│  ┌─── Remove Columns ──────────────────────┐ │
│  │  ☑ Name   ☑ Age   ☐ City   ☐ Salary    │ │
│  │  [Apply: Drop Selected]                 │ │
│  └──────────────────────────────────────────┘ │
│                                               │
│  ┌─── Handle Missing Values ────────────────┐ │
│  │  [Drop All Null Rows] [Drop Duplicates]  │ │
│  │  Column: [Select ▼]  Fill: [Mean ▼] [Apply] │
│  └──────────────────────────────────────────┘ │
│                                               │
│  ┌─── Transform ────────────────────────────┐ │
│  │  Column: [Select ▼]  Cast to: [int ▼]   │ │
│  │  [Apply Cast]  [Rename Column]           │ │
│  └──────────────────────────────────────────┘ │
│                                               │
│  ┌─── Operations History ───────────────────┐ │
│  │  • Dropped columns: Name, Age          │ │
│  │    — 2026-06-08 14:30:22               │ │
│  │  • Filled nulls in City with 'Unknown' │ │
│  │    — 2026-06-08 14:31:05               │ │
│  └──────────────────────────────────────────┘ │
│                                               │
│  [Undo Ctrl+Z]  [Export Cleaned Data]         │
└──────────────────────────────────────────────┘
```

### Widgets

| Widget | Type | Purpose |
|--------|------|---------|
| `col_checklist` | `ListView` | All columns with toggle switches |
| `drop_cols_btn` | `Button` | Drop selected columns |
| `dropna_btn` | `Button` | Drop all null rows |
| `drop_duplicates_btn` | `Button` | Drop duplicate rows |
| `fill_col_select` | `Select` | Column to fill nulls |
| `fill_strategy` | `Select` | Strategy: Mean/Median/Mode/Constant |
| `fill_constant_input` | `Input` | Custom value when strategy = Constant |
| `fill_apply_btn` | `Button` | Apply fill operation |
| `cast_col_select` | `Select` | Column to cast |
| `cast_type_select` | `Select` | Target dtype: int/float/str/datetime |
| `cast_apply_btn` | `Button` | Apply cast |
| `rename_col_select` | `Select` | Column to rename |
| `rename_input` | `Input` | New column name |
| `rename_apply_btn` | `Button` | Apply rename |
| `history_list` | `ListView` | Scrollable operations log |
| `undo_btn` | `Button` | Undo last operation |
| `export_btn` | `Button` | Export cleaned data |

### Operations

**1. Column Removal (FR-06-01, FR-06-02)**
- `col_checklist`: Toggle items per column
- [Drop Selected] → confirm dialog → `app.engine.drop_columns(selected)`
- Shows count of columns to be dropped

**2. Drop Null Rows (FR-06-03)**
- [Drop All Null Rows] → confirmation dialog showing count of rows that will be dropped
- On confirm → `app.engine.dropna()`
- Show notification: "Dropped X rows with null values"

**3. Drop Duplicates (FR-06-04)**
- [Drop Duplicates] → compute `df.duplicated().sum()` → show preview count
- Confirmation dialog → `app.engine.drop_duplicates()`
- Show notification: "Removed X duplicate rows"

**4. Fill Null Values (FR-06-05)**
- Select column, select strategy
- Mean/Median/Mode → compute from column data
- Constant → show `fill_constant_input`
- [Apply] → `app.engine.fillna(col, strategy, value)`

**5. Type Cast (FR-06-06)**
- Select column, select target dtype
- [Apply Cast] → `app.engine.astype(col, dtype)`
- Error handling if cast fails (e.g., "abc" → int) → notification

**6. Rename Column (FR-06-07)**
- Select column → `rename_input` pre-filled with current name
- Edit and [Apply] → `app.engine.rename_column(old, new)`

**7. Operations History (FR-06-08)**
- `app.engine.history` provides list of dicts:
  ```python
  {"action": "drop_columns", "target": "Name, Age", "timestamp": "2026-06-08 14:30:22"}
  ```
- Display in `history_list` with human-readable formatting
- Auto-scroll to most recent entry

**8. Undo (FR-06-09)**
- [Undo] or `Ctrl+Z` → `app.engine.undo()`
- If no operation to undo → notification "Nothing to undo"
- Re-enable if previous operation exists

**9. Export (FR-06-10)**
- [Export Cleaned Data] → modal with format selector (CSV/JSON) and directory picker
- `app.engine.export_csv(path)` or `app.engine.export_json(path)`
- Show success notification with path

### Confirmation Dialogs

All destructive operations use a confirmation modal:

```python
class ConfirmDialog(ModalScreen):
    """Are you sure? [Confirm] [Cancel]"""
```

Dangerous operations requiring confirmation:
- Drop columns
- Drop all null rows
- Drop duplicates

### Data Refresh

After any cleaning operation:
- Call `self.app.engine` method
- Notify app to update reactive state
- Data/Statistics/Charts tabs will re-render automatically via `watch_df`

### Edge Cases

- No data loaded → all buttons disabled, show "Load a file first"
- No columns selected for removal → button disabled
- All columns removed → show "No columns remaining" warning
- Fill null on column with no nulls → notification "No null values in column"
- Cast fails → error notification with reason
- Undo with no history → notification "No operations to undo"
- Column has already been renamed → rename UI shows current name
- Export with no write permission → error notification
- History list very long (> 50 entries) → scrollable
- Duplicate drop on already clean data → "No duplicates found"
- Null drop on already clean data → "No null values found"

---

## Tests

- Column checklist shows all columns with toggles
- Drop columns removes selected columns
- Drop null rows with confirmation
- Drop duplicates with preview count
- Fill null with mean/median/mode/constant
- Type cast to different dtype
- Rename column updates column name
- Operations history shows correct entries
- Undo restores previous state
- Export triggers file save
- Confirmation dialog appears for destructive operations
- All buttons disabled when no data loaded
