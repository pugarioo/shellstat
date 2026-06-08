import pandas as pd


class DataEngine:
    def __init__(self) -> None:
        self._df_original: pd.DataFrame | None = None
        self._df: pd.DataFrame | None = None
        self._filepath: str | None = None

    def load(self, filepath: str) -> pd.DataFrame:
        ...
