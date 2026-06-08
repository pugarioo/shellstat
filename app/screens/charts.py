from textual.containers import Vertical
from textual.widgets import Static


class ChartsScreen(Vertical):
    def compose(self):
        yield Static("Charts — Visualizations", classes="accent")
