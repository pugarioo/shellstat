from textual.containers import Vertical
from textual.widgets import Static


class CleanScreen(Vertical):
    def compose(self):
        yield Static("Clean — Data Cleaning", classes="accent")
