# Implementation Plan: app-shell

**Branch:** `app-shell`
**Modules:** `shellstat.py`, `app/app.py`, `app/styles/dark.tcss`, `app/styles/light.tcss`
**Dependencies:** infrastructure (config, utils)

---

## Objective

Implement the CLI entry point, main Textual App class, and theme stylesheets. This creates the application skeleton that all screens plug into.

---

## `shellstat.py` — CLI Entry Point

### Behavior

```
python shellstat.py                    → Home screen with file picker
python shellstat.py --file data.csv    → Pre-load data.csv, show Data tab
python shellstat.py --theme light      → Start with light theme
```

### Implementation

- `argparse` with `--file`, `--theme` (choices: dark/light, default: dark)
- `main()` creates `ShellStatApp` instance and calls `.run()`
- Pass CLI args to the app via constructor or environment
- Handle `KeyboardInterrupt` cleanly — no traceback to terminal

### Edge Cases

- `--file` with invalid path → app still launches, Home screen shows error toast
- Unknown argument → `argparse` handles error message
- Ctrl+C during load → graceful shutdown

---

## `app/app.py` — ShellStatApp

### Class: `ShellStatApp(App)`

```python
class ShellStatApp(App[None]):
    CSS_PATH = "styles/dark.tcss"
    TITLE = "ShellStat"
    SUB_TITLE = "v1.0.0"
    BINDINGS = [...]
```

### Keybindings

| Key | Action |
|-----|--------|
| F1–F5 | Switch to Home/Data/Statistics/Charts/Clean tab |
| Ctrl+P | Command palette (Textual built-in) |
| Ctrl+O | Open file picker |
| Ctrl+R | Reload current file |
| Ctrl+E | Export current DataFrame |
| Ctrl+T | Toggle dark/light theme |
| F12 / ? | Toggle help panel |
| Ctrl+Q / q | Quit |
| Escape | Clear filter / close modal |

### Layout

```
┌──────────────────────────────────────────────┐
│ Header: ShellStat  │  Tab Title  │  v1.0.0   │
├──────────────────────────────────────────────┤
│                                              │
│  TabbedContent: Home | Data | Stats | ...   │
│                                              │
├──────────────────────────────────────────────┤
│ Footer: F1-Home F2-Data ... │ file.csv 100x5 │
└──────────────────────────────────────────────┘
```

### Reactive State

- `df` (DataFrame | None) — mounted reactive
- `filepath` (str | None)
- `theme` (str) — `"dark"` or `"light"`
- `status_text` (str) — file info for footer

### Theme Toggle (`action_toggle_theme`)

- Toggle `self.theme` between `"dark"` and `"light"`
- Swap `CSS_PATH` between `"styles/dark.tcss"` and `"styles/light.tcss"`
- Call `self.refresh_css()`
- Save preference via `ConfigManager`

### Help Modal (`action_toggle_help`)

- `ModalScreen` with a `DataTable` listing all keybindings
- Close on Escape or F12 again

### Screen Registration

```python
SCREENS = {
    "home": HomeScreen,
    "data": DataScreen,
    "stats": StatsScreen,
    "charts": ChartsScreen,
    "clean": CleanScreen,
}
```

### on_mount

- If `--file` was provided, trigger file load
- Otherwise show the Home tab by default

---

## `app/styles/dark.tcss` — Modern Dark Theme

```css
/* ── ShellStat Dark Theme ───────────────────────────── */
/* Inspired by btop, opencode, Claude Code — deep base,  */
/* vibrant accents, minimal chrome, spacious layout      */
/* ───────────────────────────────────────────────────── */

Screen {
    background: #0D1117;
}
```

### Color Palette

| Role | Hex | Usage |
|------|-----|-------|
| Background | `#0D1117` | Base screen bg |
| Surface | `#161B22` | Cards, panels, containers |
| Surface alt | `#21262D` | Hover states, active items |
| Border | `#30363D` | Subtle separators |
| Accent | `#58A6FF` | Active tabs, primary buttons, links |
| Accent green | `#3FB950` | Success, confirmations |
| Accent orange | `#F78166` | Warnings, highlights |
| Accent red | `#F85149` | Errors, null indicators |
| Text primary | `#F0F6FC` | Main body text |
| Text secondary | `#8B949E` | Labels, hints, metadata |
| Text muted | `#484F58` | Disabled, placeholders |

### Widget Styles

```css
Screen { background: #0D1117; }

/* ── Header ────────────────────────────────────────── */
Header {
    background: #161B22;
    color: #F0F6FC;
    text-style: bold;
    padding: 0 1;
}

/* ── Footer ────────────────────────────────────────── */
Footer {
    background: #161B22;
    color: #8B949E;
    padding: 0 1;
}

/* ── Tabs ──────────────────────────────────────────── */
TabbedContent {
    background: #0D1117;
}
TabbedContent > TabPane {
    background: #0D1117;
}
TabbedContent > TabPane > * {
    background: #0D1117;
    color: #F0F6FC;
}
TabbedContent > .tabbed-content--tabs {
    background: #161B22;
    padding: 0 0;
}
TabbedContent Tab {
    background: #161B22;
    color: #8B949E;
    padding: 1 2;
    text-style: bold;
}
TabbedContent Tab:hover {
    background: #21262D;
    color: #F0F6FC;
}
TabbedContent Tab.--active {
    background: #0D1117;
    color: #58A6FF;
    text-style: bold;
}

/* ── DataTable ─────────────────────────────────────── */
DataTable {
    background: #0D1117;
    color: #F0F6FC;
    border: none;
}
DataTable > .datatable--header {
    background: #161B22;
    color: #58A6FF;
    text-style: bold;
}
DataTable > .datatable--header:hover {
    background: #21262D;
}
DataTable > .datatable--cursor {
    background: #1F2A3F;
}
DataTable > .datatable--odd-row {
    background: #0D1117;
}
DataTable > .datatable--even-row {
    background: #11161E;
}

/* ── Input ─────────────────────────────────────────── */
Input {
    background: #161B22;
    color: #F0F6FC;
    border: none;
    padding: 1 2;
}
Input:focus {
    border: tall #58A6FF;
}
Input.placeholder {
    color: #484F58;
}

/* ── Buttons ───────────────────────────────────────── */
Button {
    background: #21262D;
    color: #F0F6FC;
    border: none;
    padding: 1 2;
    min-width: 10;
}
Button:hover {
    background: #30363D;
}
Button.primary {
    background: #58A6FF;
    color: #0D1117;
    text-style: bold;
}
Button.primary:hover {
    background: #79C0FF;
}
Button.success {
    background: #3FB950;
    color: #0D1117;
    text-style: bold;
}
Button.error {
    background: #F85149;
    color: #0D1117;
    text-style: bold;
}

/* ── Select / Dropdown ─────────────────────────────── */
Select {
    background: #161B22;
    color: #F0F6FC;
    border: none;
    padding: 0 1;
}
Select:focus {
    border: tall #58A6FF;
}
Select > .select--label {
    color: #8B949E;
}

/* ── Static Text / Labels ──────────────────────────── */
Static {
    background: transparent;
    color: #F0F6FC;
}
Static.muted {
    color: #8B949E;
}
Static.accent {
    color: #58A6FF;
}
Static.success {
    color: #3FB950;
}
Static.error {
    color: #F85149;
}

/* ── ListView ───────────────────────────────────────── */
ListView {
    background: #0D1117;
    color: #F0F6FC;
    border: none;
}
ListView > ListItem {
    background: #161B22;
    padding: 0 1;
}
ListView > ListItem:hover {
    background: #21262D;
}
ListView > ListItem.--highlight {
    background: #1F2A3F;
}

/* ── Switch / Toggle ────────────────────────────────── */
Switch {
    color: #58A6FF;
}
Switch.--off {
    color: #484F58;
}

/* ── Tree / File Browser ───────────────────────────── */
Tree {
    background: #0D1117;
    color: #F0F6FC;
    border: none;
}
Tree > .tree--label {
    padding: 0 1;
}
Tree > .tree--highlight {
    background: #1F2A3F;
}

/* ── Scrollbar ─────────────────────────────────────── */
Scrollbar {
    background: #161B22;
}
Scrollbar > .scrollbar--bar {
    background: #21262D;
}
Scrollbar > .scrollbar--grabber {
    background: #30363D;
}
Scrollbar > .scrollbar--grabber:hover {
    background: #58A6FF;
}

/* ── Progress Bar ──────────────────────────────────── */
ProgressBar {
    background: #21262D;
    color: #58A6FF;
}
ProgressBar > .progress--bar {
    background: #58A6FF;
}

/* ── Notification / Toast ──────────────────────────── */
Notification {
    background: #21262D;
    color: #F0F6FC;
    border: tall #58A6FF;
    padding: 1 2;
}
Notification.error {
    border: tall #F85149;
}
Notification.success {
    border: tall #3FB950;
}

/* ── Modal / Dialog ────────────────────────────────── */
ModalScreen {
    background: #0D1117;
}
```

## `app/styles/light.tcss` — Modern Light Theme

```css
/* ── ShellStat Light Theme ──────────────────────────── */
/* Clean, professional light mode                       */
/* ──────────────────────────────────────────────────── */

Screen {
    background: #F6F8FA;
}
Header {
    background: #FFFFFF;
    color: #1F2328;
    text-style: bold;
    padding: 0 1;
    border-bottom: solid #D0D7DE;
}
Footer {
    background: #FFFFFF;
    color: #656D76;
    padding: 0 1;
    border-top: solid #D0D7DE;
}
TabbedContent {
    background: #F6F8FA;
}
TabbedContent > TabPane {
    background: #F6F8FA;
}
TabbedContent > TabPane > * {
    background: #F6F8FA;
    color: #1F2328;
}
TabbedContent > .tabbed-content--tabs {
    background: #FFFFFF;
    border-bottom: solid #D0D7DE;
}
TabbedContent Tab {
    background: #FFFFFF;
    color: #656D76;
    padding: 1 2;
    text-style: bold;
}
TabbedContent Tab:hover {
    background: #F6F8FA;
    color: #1F2328;
}
TabbedContent Tab.--active {
    background: #F6F8FA;
    color: #0969DA;
    text-style: bold;
}
DataTable {
    background: #F6F8FA;
    color: #1F2328;
    border: none;
}
DataTable > .datatable--header {
    background: #FFFFFF;
    color: #0969DA;
    text-style: bold;
    border-bottom: solid #D0D7DE;
}
DataTable > .datatable--cursor {
    background: #DDF4FF;
}
DataTable > .datatable--even-row {
    background: #FFFFFF;
}
DataTable > .datatable--odd-row {
    background: #F6F8FA;
}
Input {
    background: #FFFFFF;
    color: #1F2328;
    border: solid #D0D7DE;
    padding: 1 2;
}
Input:focus {
    border: tall #0969DA;
}
Input.placeholder {
    color: #8C959F;
}
Button {
    background: #F6F8FA;
    color: #1F2328;
    border: solid #D0D7DE;
    padding: 1 2;
    min-width: 10;
}
Button:hover {
    background: #E8ECF0;
}
Button.primary {
    background: #0969DA;
    color: #FFFFFF;
    text-style: bold;
    border: none;
}
Button.primary:hover {
    background: #0550AE;
}
Button.success {
    background: #1A7F37;
    color: #FFFFFF;
    text-style: bold;
    border: none;
}
Button.error {
    background: #CF222E;
    color: #FFFFFF;
    text-style: bold;
    border: none;
}
Select {
    background: #FFFFFF;
    color: #1F2328;
    border: solid #D0D7DE;
}
Select:focus {
    border: tall #0969DA;
}
Select > .select--label {
    color: #656D76;
}
Static {
    background: transparent;
    color: #1F2328;
}
Static.muted {
    color: #656D76;
}
Static.accent {
    color: #0969DA;
}
Static.success {
    color: #1A7F37;
}
Static.error {
    color: #CF222E;
}
ListView {
    background: #F6F8FA;
    color: #1F2328;
    border: none;
}
ListView > ListItem {
    background: #FFFFFF;
}
ListView > ListItem:hover {
    background: #F6F8FA;
}
ListView > ListItem.--highlight {
    background: #DDF4FF;
}
Tree {
    background: #F6F8FA;
    color: #1F2328;
    border: none;
}
Tree > .tree--highlight {
    background: #DDF4FF;
}
Scrollbar { background: #F6F8FA; }
Scrollbar > .scrollbar--bar { background: #D0D7DE; }
Scrollbar > .scrollbar--grabber { background: #8C959F; }
Scrollbar > .scrollbar--grabber:hover { background: #0969DA; }
ProgressBar {
    background: #D0D7DE;
    color: #0969DA;
}
ProgressBar > .progress--bar {
    background: #0969DA;
}
ModalScreen {
    background: rgba(0,0,0,0.3);
}
```

---

## Tests

- Launch app with no args → Home screen visible
- Launch with `--theme light` → light theme active
- Ctrl+Q quits cleanly
- F1–F5 switch tabs
- F12 toggles help modal
- Ctrl+T toggles theme
