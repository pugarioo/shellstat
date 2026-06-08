# Implementation Plan: infrastructure

**Branch:** `infrastructure`
**Modules:** `app/config.py`, `app/utils.py`
**Dependencies:** None (foundation modules)

---

## Objective

Implement the configuration manager and utility helper functions that all other modules depend on.

---

## `app/config.py` — ConfigManager

### Class: `ConfigManager`

**File:** `~/.shellstat/config.json`

```
{
  "last_file_path": "/home/user/data.csv",
  "theme": "dark",
  "recent_files": [...]
}
```

### Methods

| Method | Description |
|--------|-------------|
| `__init__()` | Ensure `~/.shellstat/` exists. Load config from JSON if present, else use defaults. |
| `get(key, default=None)` | Return config value by key. |
| `set(key, value)` | Set config value and persist. |
| `last_file_path` (property) | Get/set the most recently opened file path. |
| `theme` (property) | Get/set color theme — `"dark"` or `"light"`, validated. |
| `recent_files` (property) | Get the list of recent file paths (max 5). `add_recent_file(path)` inserts at front, deduplicates, trims. |
| `list()` | Return full config dict (for inspection). |

### Edge Cases

- Config file missing/corrupted → silently recreate with defaults
- `~/.shellstat/` not writable → fall back to defaults, no crash

---

## `app/utils.py` — Utility Functions

### Functions

| Function | Description |
|----------|-------------|
| `format_bytes(n: int) -> str` | Convert bytes → "1.2 KB", "34.5 MB", etc. |
| `format_number(n: float, decimals: int = 4) -> str` | Round and format with 4 decimal places. Handle `NaN` → `"NaN"`. |
| `format_shape(rows: int, cols: int) -> str` | `"1,000 rows × 50 columns"` with comma separator. |
| `infer_dtype_label(dtype: str) -> str` | `"int64"` → `"int"`, `"float64"` → `"float"`, `"object"` → `"str"`, `"datetime64[ns]"` → `"datetime"` |
| `validate_file_path(path: str) -> tuple[bool, str]` | Returns `(True, "")` if valid, `(False, reason)` if not. Checks: exists, is file, readable, extension in `SUPPORTED_EXTENSIONS`. |
| `SUPPORTED_EXTENSIONS: set[str]` | `{".csv", ".tsv", ".xlsx", ".xls", ".json"}` |
| `truncate(text: str, max_len: int = 50) -> str` | Truncate with `...` if longer than `max_len`. |

### Edge Cases

- `format_number(None)` → `"NaN"`
- `format_bytes(0)` → `"0 B"`
- `validate_file_path` with empty string → `(False, "Path is empty")`
- `validate_file_path` with unsupported extension → `(False, "Unsupported file format...")`

---

## Tests (`tests/test_config.py`, `tests/test_utils.py`)

- Test config load with missing file
- Test config save and reload
- Test `recent_files` dedup and max-5 limit
- Test all format functions with edge inputs
- Test `validate_file_path` with all valid/invalid scenarios
