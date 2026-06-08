import math
import tempfile
from pathlib import Path

from app.utils import (
    format_bytes,
    format_number,
    format_shape,
    infer_dtype_label,
    validate_file_path,
    truncate,
    SUPPORTED_EXTENSIONS,
)


class TestFormatBytes:
    def test_zero(self):
        assert format_bytes(0) == "0 B"

    def test_bytes(self):
        assert format_bytes(500) == "500 B"

    def test_kilobytes(self):
        result = format_bytes(2048)
        assert "KB" in result

    def test_megabytes(self):
        result = format_bytes(5_242_880)
        assert "MB" in result

    def test_gigabytes(self):
        result = format_bytes(2_147_483_648)
        assert "GB" in result

    def test_negative(self):
        assert format_bytes(-1) == "0 B"


class TestFormatNumber:
    def test_normal(self):
        assert format_number(3.14159) == "3.1416"

    def test_nan(self):
        assert format_number(float("nan")) == "NaN"

    def test_none(self):
        assert format_number(None) == "NaN"

    def test_custom_decimals(self):
        assert format_number(1.23456, decimals=2) == "1.23"

    def test_integer(self):
        assert format_number(42.0) == "42.0000"


class TestFormatShape:
    def test_small(self):
        assert format_shape(100, 5) == "100 rows \u00d7 5 cols"

    def test_large(self):
        assert format_shape(100000, 50) == "100,000 rows \u00d7 50 cols"


class TestInferDtypeLabel:
    def test_int64(self):
        assert infer_dtype_label("int64") == "int"

    def test_object(self):
        assert infer_dtype_label("object") == "str"

    def test_unknown(self):
        assert infer_dtype_label("unknown_type") == "unknown_type"

    def test_float64(self):
        assert infer_dtype_label("float64") == "float"

    def test_bool(self):
        assert infer_dtype_label("bool") == "bool"


class TestValidateFilePath:
    def test_empty_path(self):
        valid, msg = validate_file_path("")
        assert not valid
        assert "empty" in msg.lower()

    def test_whitespace_path(self):
        valid, msg = validate_file_path("   ")
        assert not valid

    def test_non_existent(self):
        valid, msg = validate_file_path("/nonexistent/file.csv")
        assert not valid
        assert "not found" in msg.lower()

    def test_unsupported_extension(self, tmp_path):
        f = tmp_path / "data.txt"
        f.write_text("hello")
        valid, msg = validate_file_path(str(f))
        assert not valid
        assert "unsupported" in msg.lower()

    def test_valid_csv(self, tmp_path):
        f = tmp_path / "data.csv"
        f.write_text("a,b\n1,2")
        valid, msg = validate_file_path(str(f))
        assert valid
        assert msg == ""

    def test_valid_json(self, tmp_path):
        f = tmp_path / "data.json"
        f.write_text('{"a": 1}')
        valid, msg = validate_file_path(str(f))
        assert valid

    def test_valid_xlsx(self, tmp_path):
        f = tmp_path / "data.xlsx"
        f.write_text("dummy")
        valid, msg = validate_file_path(str(f))
        assert valid


class TestTruncate:
    def test_short(self):
        assert truncate("hello") == "hello"

    def test_exact(self):
        assert truncate("a" * 50) == "a" * 50

    def test_long(self):
        result = truncate("a" * 60, max_len=10)
        assert result == "aaaaaaa..."
        assert len(result) == 10
