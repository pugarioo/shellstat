# Implementation Plan: home-screen

**Branch:** `home-screen`
**Module:** `app/screens/home.py`
**Dependencies:** infrastructure, engine, app-shell

---

## Objective

Implement the Home tab — the file loading interface. This is the first screen users see on startup (unless `--file` was provided).

---

## `app/screens/home.py` — HomeScreen

### Class: `HomeScreen(Screen)`

```python
class HomeScreen(Screen):
    BINDINGS = [
        ("ctrl+o", "open_file", "Open File"),
        ("ctrl+r", "reload_file", "Reload"),
    ]
```

### Layout

```
┌──────────────────────────────────────────────┐
│  Welcome to ShellStat                         │
│                                               │
│  ┌──────────────────────────────────────────┐ │
│  │  File Browser (DirectoryTree)           │ │
│  │  ~/                                     │ │
│  │  ├── Documents/                         │ │
│  │  │   ├── data.csv                       │ │
│  │  │   └── report.xlsx                    │ │
│  │  └── Downloads/                         │ │
│  └──────────────────────────────────────────┘ │
│                                               │
│  ┌──────────────────────────────────────────┐ │
│  │  Recent Files                            │ │
│  │  • /home/user/data.csv                   │ │
│  │  • /home/user/stats.json                 │ │
│  └──────────────────────────────────────────┘ │
│                                               │
│  [Load Selected] [Reload Current]             │
└──────────────────────────────────────────────┘
```

### Widgets

| Widget | Type | Purpose |
|--------|------|---------|
| `title` | `Static` | Welcome message with app name and brief description |
| `file_tree` | `DirectoryTree` | Navigable file system browser |
| `recent_list` | `ListView` | Recent files from `ConfigManager` |
| `load_button` | `Button` | Load the selected file |
| `reload_button` | `Button` | Reload current file (reset cleaning) |
| `status_label` | `Static` | Shows loaded file info or status messages |

### Behavior

**`on_mount()`**
- Populate `recent_list` from `ConfigManager.recent_files`
- If app already has a file loaded, show file info in `status_label`

**DirectoryTree click / selection**
- On single click, highlight the file
- On double-click or Enter on a `.csv`/`.xlsx`/`.json` file, trigger preview

**File Preview Modal** (`show_preview(filepath)`)
- Read first 5 rows via `pd.read_csv(filepath, nrows=5)` (same for other formats)
- Show a `ModalScreen` with:
  - File name and size
  - Column count and names
  - First 5 rows in a `DataTable`
  - [Load] and [Cancel] buttons
- On [Load], call `app.engine.load(filepath)`
- On success → switch to Data tab, update `recent_files`
- On error → show error notification

**Progress bar for large files**
- If file > 5 MB, show `ProgressBar` widget during load
- Use Textual's `Worker` or thread to keep UI responsive

**Error handling**
- Invalid file → `app.notify("Error: ...", severity="error")`
- Unsupported extension → notify with list of supported formats
- Permission denied → notify

**Reload**
- `action_reload_file()` → call `app.engine.reload()`, notify success
- Only available if `app.engine.is_loaded`

**Keyboard shortcuts**
- `Ctrl+O` → focus file tree
- `Ctrl+R` → reload
- `Enter` on selected file → show preview

### Edge Cases

- DirectoryTree shows directories + files; only selectable files have the right extension
- Recent files list empty → show "No recent files" placeholder
- File is deleted between listing and loading → error notification
- File loads successfully but has 0 rows → warn user
- File has 500+ columns → warn about horizontal scroll

---

## Tests

- `DirectoryTree` shows filesystem
- Clicking a `.csv` file triggers preview
- Preview modal shows first 5 rows
- [Load] button triggers engine load
- Loading success switches to Data tab
- Loading failure shows error notification
- Reload resets cleaning operations
- Recent files list populates from config
