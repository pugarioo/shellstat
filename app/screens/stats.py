from textual.containers import Vertical
from textual.widgets import Static


class StatsScreen(Vertical):
    def compose(self):
        yield Static("Statistics — Summary & Analysis", classes="accent")
