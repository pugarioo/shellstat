# Implementation Plan: engine

**Branch:** `engine`
**Module:** `app/engine.py`
**Dependencies:** infrastructure (utils for formatting)

---

## Objective

Implement the `DataEngine` class — the core data processing layer that wraps pandas and serves all screen modules. This is the single source of truth for the loaded DataFrame and all transformations.

---

## `app/engine.py` — DataEngine

### Class: `DataEngine`

```python
class DataEngine:
    def __init__(self) -> None:
        self._df_original: pd.DataFrame | None = None  # immutable original
        self._df: pd.DataFrame | None = None             # working copy
        self._filepath: str | None = None
        self._history: list[dict] = []                   # audit log
        self._snapshot: pd.DataFrame | None = None       # for single undo
```

### Data Loading

| Method | Description |
|--------|-------------|
| `load(self, filepath: str) -> pd.DataFrame` | Detect extension → call appropriate pandas reader. Store result in both `_df_original` and `_df`. Return `_df`. |
| `reload(self) -> None` | Reset `_df` from `_df_original`. Clear history. |

**Format handling:**

- `.csv` / `.tsv` → `pd.read_csv()` with auto-delimiter detection (`csv.Sniffer`)
- `.xlsx` / `.xls` → `pd.read_excel()`
- `.json` → `pd.read_json()`

**Errors:** Wrap each reader in try/except. On failure, raise `DataEngineError` with descriptive message.

### Statistics

| Method | Returns | Description |
|--------|---------|-------------|
| `describe()` | `pd.DataFrame` | `_df.describe(include='all')`, values rounded to 4dp |
| `missing_values()` | `list[dict]` | Per column: `{"column": str, "null_count": int, "null_pct": float}` |
| `dtypes_info()` | `list[dict]` | Per column: `{"column": str, "dtype": str, "unique_count": int}` |
| `correlation()` | `pd.DataFrame` | `_df.corr(numeric_only=True)`, NaN if < 2 numeric cols |
| `value_counts(col: str, n: int = 10)` | `pd.DataFrame` | Top `n` values from `_df[col].value_counts()` |

### Filtering

| Method | Description |
|--------|-------------|
| `filter(self, expr: str) -> pd.DataFrame` | Execute `_df.query(expr)`. Return filtered copy (do not mutate `_df`). |
| `clear_filter(self) -> None` | No-op (filtering is read-only, done in screen layer). |

### Data Cleaning

Each cleaning method:
1. Saves a snapshot (`_df.copy()`) before mutation
2. Mutates `_df`
3. Logs to `_history`
4. Called `undo()` restores last snapshot

| Method | Description |
|--------|-------------|
| `drop_columns(cols: list[str])` | `_df.drop(columns=cols, inplace=True)` |
| `dropna()` | `_df.dropna(inplace=True)`. Returns count of dropped rows. |
| `drop_duplicates()` | `_df.drop_duplicates(inplace=True)`. Returns count of dropped rows. |
| `fillna(col: str, strategy: str, value=None)` | Fill nulls in `col` using `"mean"`, `"median"`, `"mode"`, or constant `value`. |
| `astype(col: str, dtype: str)` | `_df[col] = _df[col].astype(dtype)`. Valid dtypes: `"int64"`, `"float64"`, `"str"`, `"datetime64[ns]"`. |
| `rename_column(old: str, new: str)` | `_df.rename(columns={old: new}, inplace=True)` |
| `undo()` | Restore `_df` from `_snapshot`. Clear snapshot. Return `False` if no snapshot. |

### Export

| Method | Description |
|--------|-------------|
| `export_csv(path: str)` | `_df.to_csv(path, index=False)` |
| `export_json(path: str)` | `_df.to_json(path, orient="records")` |

### Properties

| Property | Returns |
|----------|---------|
| `df` | Current working DataFrame (`_df`) |
| `filepath` | `_filepath` |
| `file_name` | Basename of `_filepath` or `"No file"` |
| `shape` | `_df.shape` or `(0, 0)` |
| `memory_usage` | `_df.memory_usage(deep=True).sum()` in bytes |
| `columns` | `_df.columns.tolist()` or `[]` |
| `is_loaded` | `_df is not None` |
| `history` | `_history` list |

### Exceptions

```python
class DataEngineError(Exception):
    """Base exception for DataEngine errors."""
```

### Edge Cases

- `load()` on empty file → error
- `load()` on file with no supported extension → error
- `describe()` when no numeric columns → return empty DataFrame, not crash
- `correlation()` with single column → empty DataFrame
- `filter()` with invalid expression → error, don't crash
- `fillna()` on non-existent column → error
- `drop_columns()` with non-existent column → error
- `undo()` with no history → silent no-op

---

## Tests (`tests/test_engine.py`)

- Load CSV → DataFrame populated
- Load Excel → DataFrame populated
- Load JSON → DataFrame populated
- Load invalid file → DataEngineError
- Load unsupported extension → DataEngineError
- `describe()` returns expected shape
- `missing_values()` per-column correct
- `correlation()` on numeric data
- `filter()` with valid expression
- `filter()` with invalid expression → error
- `drop_columns()` removes correct columns
- `dropna()` removes null rows
- `drop_duplicates()` removes duplicates
- `fillna(mean/median/mode/const)` works
- `astype()` casts correctly
- `rename_column()` updates column name
- `undo()` restores previous state
- `export_csv()` writes valid file
- `export_json()` writes valid file
- History log has correct entries after each operation
