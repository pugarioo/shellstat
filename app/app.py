from pathlib import Path

import pandas as pd
from textual.app import App
from textual.binding import Binding
from textual.screen import ModalScreen
from textual.widgets import (
    Footer,
    Header,
    Label,
    TabbedContent,
    TabPane,
    DataTable,
    Static,
    ListView,
    ListItem,
)

from app.config import ConfigManager
from app.engine import DataEngine
from app.screens.home import HomeScreen
from app.screens.data import DataScreen
from app.screens.stats import StatsScreen
from app.screens.charts import ChartsScreen
from app.screens.clean import CleanScreen

from app.utils import format_shape, format_bytes


class HelpModal(ModalScreen):
    BINDINGS = [
        ("escape", "dismiss"),
        ("f12", "dismiss"),
        ("?", "dismiss"),
    ]

    def compose(self):
        yield Static("Keyboard Shortcuts", classes="accent")
        yield DataTable()
        yield Label("Press Escape, F12, or ? to close", classes="muted")

    def on_mount(self):
        table = self.query_one(DataTable)
        table.add_columns("Key", "Action")
        shortcuts = [
            ("F1 – F5", "Switch tabs (Home / Data / Stats / Charts / Clean)"),
            ("Ctrl+P", "Open command palette"),
            ("Ctrl+O", "Open file picker"),
            ("Ctrl+R", "Reload current file"),
            ("Ctrl+E", "Export current DataFrame"),
            ("Ctrl+F", "Search column (Data tab)"),
            ("Ctrl+Z", "Undo last cleaning (Clean tab)"),
            ("Ctrl+T", "Toggle dark / light theme"),
            ("/  or  Ctrl+L", "Focus filter bar (Data tab)"),
            ("Escape", "Clear filter / close modal"),
            ("F12  or  ?", "Toggle this help panel"),
            ("Ctrl+Q  or  q", "Quit"),
        ]
        for key, action in shortcuts:
            table.add_row(key, action)


class ShellStatApp(App):
    TITLE = "ShellStat"
    SUB_TITLE = "v1.0.0"
    CSS_PATH = "styles/dark.tcss"

    BINDINGS = [
        Binding("f1", "switch_tab('home')", "Home", show=True),
        Binding("f2", "switch_tab('data')", "Data", show=True),
        Binding("f3", "switch_tab('stats')", "Stats", show=True),
        Binding("f4", "switch_tab('charts')", "Charts", show=True),
        Binding("f5", "switch_tab('clean')", "Clean", show=True),
        Binding("ctrl+o", "open_file", "Open File", show=False),
        Binding("ctrl+r", "reload_file", "Reload", show=False),
        Binding("ctrl+e", "export", "Export", show=False),
        Binding("ctrl+t", "toggle_theme", "Theme", show=True),
        Binding("f12", "toggle_help", "Help", show=True),
        Binding("?", "toggle_help", "Help", show=False),
        Binding("ctrl+q", "quit", "Quit", show=True),
        Binding("q", "quit", "", show=False),
    ]

    def __init__(self, cli_file: str | None = None, cli_theme: str = "dark"):
        self._theme = cli_theme
        self._cli_file = cli_file
        self._cli_theme = cli_theme
        self.engine = DataEngine()
        self.config = ConfigManager()
        super().__init__()

    def compose(self):
        yield Header(show_clock=False)
        with TabbedContent(initial="home"):
            with TabPane("Home", id="home"):
                yield HomeScreen()
            with TabPane("Data", id="data"):
                yield DataScreen()
            with TabPane("Statistics", id="stats"):
                yield StatsScreen()
            with TabPane("Charts", id="charts"):
                yield ChartsScreen()
            with TabPane("Clean", id="clean"):
                yield CleanScreen()
        yield Footer()

    def on_mount(self):
        theme = self.config.get("theme", "dark")
        if theme == "light" or self._cli_theme == "light":
            self._apply_theme("light")
        if self._cli_file:
            file_path = str(Path(self._cli_file).resolve())
            try:
                self.engine.load(file_path)
                self.config.last_file_path = file_path
            except Exception as e:
                self.notify(str(e), severity="error")

    def action_switch_tab(self, tab_id: str) -> None:
        tabs = self.query_one(TabbedContent)
        tabs.active = tab_id

    def action_toggle_theme(self) -> None:
        new_theme = "light" if self._theme == "dark" else "dark"
        self._apply_theme(new_theme)
        self.config.theme = new_theme

    def _apply_theme(self, theme: str) -> None:
        self._theme = theme
        if theme == "light":
            self.CSS_PATH = "styles/light.tcss"
        else:
            self.CSS_PATH = "styles/dark.tcss"
        self.refresh_css()

    def action_toggle_help(self) -> None:
        self.push_screen(HelpModal())

    def action_open_file(self) -> None:
        self.action_switch_tab("home")

    def action_reload_file(self) -> None:
        if self.engine.is_loaded:
            self.engine.reload()
            self.notify("File reloaded — all cleaning operations reset", severity="information")
        else:
            self.notify("No file loaded", severity="warning")

    def action_export(self) -> None:
        if not self.engine.is_loaded:
            self.notify("No data to export", severity="warning")
            return
        self.action_switch_tab("clean")
