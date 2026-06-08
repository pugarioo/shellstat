from textual.containers import Vertical
from textual.widgets import Static


class HomeScreen(Vertical):
    def compose(self):
        yield Static("Home — File Picker", classes="accent")
