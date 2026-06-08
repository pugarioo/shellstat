import csv
import io
from datetime import datetime
from pathlib import Path

import pandas as pd


class DataEngineError(Exception):
    """Base exception for DataEngine errors."""


class DataEngine:
    def __init__(self) -> None:
        self._df_original: pd.DataFrame | None = None
        self._df: pd.DataFrame | None = None
        self._filepath: str | None = None
        self._history: list[dict] = []
        self._snapshot: pd.DataFrame | None = None

    # ── Loading ─────────────────────────────────────────

    def load(self, filepath: str) -> pd.DataFrame:
        path = Path(filepath)
        ext = path.suffix.lower()

        try:
            if ext in (".csv", ".tsv"):
                self._df = self._read_csv(path)
            elif ext in (".xlsx", ".xls"):
                self._df = pd.read_excel(str(path))
            elif ext == ".json":
                self._df = pd.read_json(str(path))
            else:
                raise DataEngineError(f"Unsupported file format: {ext}")
        except DataEngineError:
            raise
        except Exception as e:
            raise DataEngineError(f"Failed to load file: {e}") from e

        self._df_original = self._df.copy()
        self._filepath = str(path.resolve())
        self._history.clear()
        self._snapshot = None
        return self._df

    def _read_csv(self, path: Path) -> pd.DataFrame:
        delimiter = self._detect_delimiter(path)
        return pd.read_csv(str(path), delimiter=delimiter)

    @staticmethod
    def _detect_delimiter(path: Path) -> str:
        try:
            with open(path) as f:
                sample = f.read(8192)
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
            return dialect.delimiter
        except (csv.Error, OSError):
            return ","

    def reload(self) -> None:
        if self._df_original is not None:
            self._df = self._df_original.copy()
            self._history.clear()
            self._snapshot = None

    # ── Statistics ──────────────────────────────────────

    def describe(self) -> pd.DataFrame:
        if self._df is None:
            return pd.DataFrame()
        return self._df.describe(include="all").round(4)

    def missing_values(self) -> list[dict]:
        if self._df is None:
            return []
        total = len(self._df)
        nulls = self._df.isnull().sum()
        result = []
        for col in self._df.columns:
            count = int(nulls[col])
            pct = round(count / total * 100, 2) if total > 0 else 0.0
            result.append({"column": col, "null_count": count, "null_pct": pct})
        return result

    def dtypes_info(self) -> list[dict]:
        if self._df is None:
            return []
        result = []
        for col in self._df.columns:
            result.append({
                "column": col,
                "dtype": str(self._df[col].dtype),
                "unique_count": int(self._df[col].nunique()),
            })
        return result

    def correlation(self) -> pd.DataFrame:
        if self._df is None:
            return pd.DataFrame()
        numeric = self._df.select_dtypes(include="number")
        if numeric.shape[1] < 2:
            return pd.DataFrame()
        return numeric.corr().round(4)

    def value_counts(self, col: str, n: int = 10) -> pd.DataFrame:
        if self._df is None or col not in self._df.columns:
            return pd.DataFrame()
        counts = self._df[col].value_counts().head(n).reset_index()
        counts.columns = [col, "count"]
        return counts

    # ── Filtering ───────────────────────────────────────

    def filter(self, expr: str) -> pd.DataFrame:
        if self._df is None:
            return pd.DataFrame()
        try:
            return self._df.query(expr)
        except Exception as e:
            raise DataEngineError(f"Invalid filter expression: {e}") from e

    # ── Cleaning ────────────────────────────────────────

    def _log(self, action: str, target: str) -> None:
        self._history.append({
            "action": action,
            "target": target,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        })

    def _save_snapshot(self) -> None:
        if self._df is not None:
            self._snapshot = self._df.copy()

    def drop_columns(self, cols: list[str]) -> None:
        if self._df is None:
            raise DataEngineError("No data loaded")
        missing = [c for c in cols if c not in self._df.columns]
        if missing:
            raise DataEngineError(f"Columns not found: {missing}")
        self._save_snapshot()
        self._df.drop(columns=cols, inplace=True)
        self._log("drop_columns", ", ".join(cols))

    def dropna(self) -> int:
        if self._df is None:
            raise DataEngineError("No data loaded")
        before = len(self._df)
        self._save_snapshot()
        self._df.dropna(inplace=True)
        dropped = before - len(self._df)
        self._log("dropna", f"dropped {dropped} rows")
        return dropped

    def drop_duplicates(self) -> int:
        if self._df is None:
            raise DataEngineError("No data loaded")
        before = len(self._df)
        self._save_snapshot()
        self._df.drop_duplicates(inplace=True)
        dropped = before - len(self._df)
        self._log("drop_duplicates", f"removed {dropped} duplicates")
        return dropped

    def fillna(self, col: str, strategy: str, value=None) -> None:
        if self._df is None:
            raise DataEngineError("No data loaded")
        if col not in self._df.columns:
            raise DataEngineError(f"Column not found: {col}")

        self._save_snapshot()
        if strategy == "mean":
            val = self._df[col].mean()
        elif strategy == "median":
            val = self._df[col].median()
        elif strategy == "mode":
            mode_vals = self._df[col].mode()
            val = mode_vals.iloc[0] if not mode_vals.empty else None
        elif strategy == "constant":
            val = value
        else:
            raise DataEngineError(f"Unknown fill strategy: {strategy}")

        self._df[col] = self._df[col].fillna(val)
        self._log("fillna", f"{col} ({strategy})")

    def astype(self, col: str, dtype: str) -> None:
        if self._df is None:
            raise DataEngineError("No data loaded")
        if col not in self._df.columns:
            raise DataEngineError(f"Column not found: {col}")
        try:
            self._save_snapshot()
            self._df[col] = self._df[col].astype(dtype)
            self._log("astype", f"{col} -> {dtype}")
        except (ValueError, TypeError) as e:
            raise DataEngineError(f"Cannot cast column '{col}' to {dtype}: {e}") from e

    def rename_column(self, old: str, new: str) -> None:
        if self._df is None:
            raise DataEngineError("No data loaded")
        if old not in self._df.columns:
            raise DataEngineError(f"Column not found: {old}")
        if new in self._df.columns and new != old:
            raise DataEngineError(f"Column already exists: {new}")
        self._save_snapshot()
        self._df.rename(columns={old: new}, inplace=True)
        self._log("rename_column", f"{old} -> {new}")

    def undo(self) -> bool:
        if self._snapshot is None:
            return False
        self._df = self._snapshot
        self._snapshot = None
        if self._history:
            self._history.pop()
        return True

    # ── Export ──────────────────────────────────────────

    def export_csv(self, path: str) -> None:
        if self._df is None:
            raise DataEngineError("No data loaded")
        try:
            self._df.to_csv(path, index=False)
        except OSError as e:
            raise DataEngineError(f"Failed to export CSV: {e}") from e

    def export_json(self, path: str) -> None:
        if self._df is None:
            raise DataEngineError("No data loaded")
        try:
            self._df.to_json(path, orient="records")
        except OSError as e:
            raise DataEngineError(f"Failed to export JSON: {e}") from e

    # ── Properties ──────────────────────────────────────

    @property
    def df(self) -> pd.DataFrame | None:
        return self._df

    @property
    def filepath(self) -> str | None:
        return self._filepath

    @property
    def file_name(self) -> str:
        if self._filepath:
            return Path(self._filepath).name
        return "No file"

    @property
    def shape(self) -> tuple[int, int]:
        if self._df is not None:
            return self._df.shape
        return (0, 0)

    @property
    def memory_usage(self) -> int:
        if self._df is not None:
            return int(self._df.memory_usage(deep=True).sum())
        return 0

    @property
    def columns(self) -> list[str]:
        if self._df is not None:
            return list(self._df.columns)
        return []

    @property
    def is_loaded(self) -> bool:
        return self._df is not None

    @property
    def history(self) -> list[dict]:
        return list(self._history)
