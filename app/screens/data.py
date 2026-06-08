from textual.containers import Vertical
from textual.widgets import Static


class DataScreen(Vertical):
    def compose(self):
        yield Static("Data — Table Viewer", classes="accent")
