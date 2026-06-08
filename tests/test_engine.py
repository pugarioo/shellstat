import json
import tempfile
from pathlib import Path

import pandas as pd
import pytest

from app.engine import DataEngine, DataEngineError


@pytest.fixture
def engine():
    return DataEngine()


@pytest.fixture
def csv_file(tmp_path):
    path = tmp_path / "test.csv"
    path.write_text("name,age,city\nAlice,30,Manila\nBob,25,Cebu\nCarol,35,Manila\nDave,null,Manila\n")
    return str(path)


@pytest.fixture
def json_file(tmp_path):
    path = tmp_path / "test.json"
    data = [
        {"name": "Alice", "age": 30, "city": "Manila"},
        {"name": "Bob", "age": 25, "city": "Cebu"},
        {"name": "Carol", "age": 35, "city": "Manila"},
    ]
    path.write_text(json.dumps(data))
    return str(path)


@pytest.fixture
def excel_file(tmp_path):
    path = tmp_path / "test.xlsx"
    df = pd.DataFrame({"name": ["Alice", "Bob"], "age": [30, 25]})
    df.to_excel(str(path), index=False)
    return str(path)


class TestLoading:
    def test_load_csv(self, engine, csv_file):
        df = engine.load(csv_file)
        assert df is not None
        assert df.shape[0] == 4
        assert list(df.columns) == ["name", "age", "city"]

    def test_load_json(self, engine, json_file):
        df = engine.load(json_file)
        assert df is not None
        assert df.shape[0] == 3

    def test_load_excel(self, engine, excel_file):
        df = engine.load(excel_file)
        assert df is not None
        assert df.shape[0] == 2

    def test_load_invalid_file(self, engine, tmp_path):
        path = tmp_path / "nonexistent.csv"
        with pytest.raises(DataEngineError):
            engine.load(str(path))

    def test_load_unsupported_extension(self, engine, tmp_path):
        path = tmp_path / "data.txt"
        path.write_text("hello")
        with pytest.raises(DataEngineError, match="Unsupported"):
            engine.load(str(path))

    def test_load_empty_csv(self, engine, tmp_path):
        path = tmp_path / "empty.csv"
        path.write_text("")
        with pytest.raises(DataEngineError):
            engine.load(str(path))

    def test_reload(self, engine, csv_file):
        engine.load(csv_file)
        original_rows = engine.shape[0]
        engine.dropna()
        assert engine.shape[0] < original_rows
        engine.reload()
        assert engine.shape[0] == original_rows

    def test_delimiter_auto_detect(self, engine, tmp_path):
        path = tmp_path / "semicolon.csv"
        path.write_text("a;b;c\n1;2;3\n")
        df = engine.load(str(path))
        assert list(df.columns) == ["a", "b", "c"]


class TestStatistics:
    def test_describe(self, engine, csv_file):
        engine.load(csv_file)
        desc = engine.describe()
        assert "age" in desc.columns or "age" in desc.index
        assert not desc.empty

    def test_describe_no_data(self, engine):
        desc = engine.describe()
        assert desc.empty

    def test_missing_values(self, engine, csv_file):
        engine.load(csv_file)
        mv = engine.missing_values()
        age_mv = next(m for m in mv if m["column"] == "age")
        assert age_mv["null_count"] == 1
        assert age_mv["null_pct"] > 0

    def test_dtypes_info(self, engine, csv_file):
        engine.load(csv_file)
        info = engine.dtypes_info()
        assert len(info) == 3
        assert any(i["column"] == "name" for i in info)

    def test_correlation(self, engine, csv_file):
        engine.load(csv_file)
        corr = engine.correlation()
        assert isinstance(corr, pd.DataFrame)

    def test_correlation_single_numeric(self, engine, tmp_path):
        path = tmp_path / "single.csv"
        path.write_text("a,b\n1,x\n2,y\n")
        engine.load(str(path))
        corr = engine.correlation()
        assert corr.empty

    def test_value_counts(self, engine, csv_file):
        engine.load(csv_file)
        vc = engine.value_counts("city")
        assert not vc.empty
        assert list(vc.columns) == ["city", "count"]


class TestFilter:
    def test_filter_valid(self, engine, csv_file):
        engine.load(csv_file)
        result = engine.filter("age > 25")
        assert len(result) == 2

    def test_filter_invalid(self, engine, csv_file):
        engine.load(csv_file)
        with pytest.raises(DataEngineError):
            engine.filter("invalid syntax @@")

    def test_filter_no_data(self, engine):
        result = engine.filter("age > 25")
        assert result.empty


class TestCleaning:
    def test_drop_columns(self, engine, csv_file):
        engine.load(csv_file)
        engine.drop_columns(["city"])
        assert "city" not in engine.columns

    def test_drop_nonexistent_column(self, engine, csv_file):
        engine.load(csv_file)
        with pytest.raises(DataEngineError):
            engine.drop_columns(["nonexistent"])

    def test_dropna(self, engine, csv_file):
        engine.load(csv_file)
        dropped = engine.dropna()
        assert dropped == 1
        assert engine.shape[0] == 3

    def test_drop_duplicates(self, engine, csv_file):
        engine.load(csv_file)
        engine.drop_duplicates()
        assert engine.shape[0] == 4  # no duplicates in the data

    def test_fillna_mean(self, engine, csv_file):
        engine.load(csv_file)
        engine.fillna("age", "mean")
        assert engine._df["age"].isnull().sum() == 0

    def test_fillna_constant(self, engine, csv_file):
        engine.load(csv_file)
        engine.fillna("age", "constant", value=99)
        assert engine._df["age"].isnull().sum() == 0

    def test_fillna_nonexistent_column(self, engine, csv_file):
        engine.load(csv_file)
        with pytest.raises(DataEngineError):
            engine.fillna("nonexistent", "mean")

    def test_astype(self, engine, csv_file):
        engine.load(csv_file)
        engine.astype("age", "float64")
        assert engine._df["age"].dtype == "float64"

    def test_astype_invalid(self, engine, csv_file):
        engine.load(csv_file)
        with pytest.raises(DataEngineError):
            engine.astype("name", "int64")

    def test_rename_column(self, engine, csv_file):
        engine.load(csv_file)
        engine.rename_column("city", "location")
        assert "location" in engine.columns
        assert "city" not in engine.columns

    def test_rename_duplicate(self, engine, csv_file):
        engine.load(csv_file)
        with pytest.raises(DataEngineError):
            engine.rename_column("city", "name")

    def test_undo(self, engine, csv_file):
        engine.load(csv_file)
        original_cols = list(engine.columns)
        engine.drop_columns(["city"])
        assert engine.columns != original_cols
        engine.undo()
        assert engine.columns == original_cols

    def test_undo_no_op(self, engine):
        assert engine.undo() is False

    def test_history(self, engine, csv_file):
        engine.load(csv_file)
        engine.drop_columns(["city"])
        engine.dropna()
        assert len(engine.history) == 2
        assert engine.history[0]["action"] == "drop_columns"
        assert engine.history[1]["action"] == "dropna"


class TestExport:
    def test_export_csv(self, engine, csv_file, tmp_path):
        engine.load(csv_file)
        out = tmp_path / "out.csv"
        engine.export_csv(str(out))
        assert out.exists()
        assert out.read_text().startswith("name,age,city")

    def test_export_json(self, engine, csv_file, tmp_path):
        engine.load(csv_file)
        out = tmp_path / "out.json"
        engine.export_json(str(out))
        assert out.exists()
        data = json.loads(out.read_text())
        assert len(data) == 4

    def test_export_no_data(self, engine, tmp_path):
        with pytest.raises(DataEngineError):
            engine.export_csv(str(tmp_path / "out.csv"))


class TestProperties:
    def test_defaults(self, engine):
        assert not engine.is_loaded
        assert engine.shape == (0, 0)
        assert engine.file_name == "No file"
        assert engine.columns == []
        assert engine.memory_usage == 0

    def test_after_load(self, engine, csv_file):
        engine.load(csv_file)
        assert engine.is_loaded
        assert engine.shape == (4, 3)
        assert engine.file_name == "test.csv"
        assert len(engine.columns) == 3

    def test_filepath(self, engine, csv_file):
        engine.load(csv_file)
        assert engine.filepath is not None
        assert engine.filepath.endswith("test.csv")
