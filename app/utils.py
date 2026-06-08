import math
import os
from pathlib import Path


SUPPORTED_EXTENSIONS: set[str] = {".csv", ".tsv", ".xlsx", ".xls", ".json"}

DTYPE_LABEL_MAP: dict[str, str] = {
    "int64": "int",
    "int32": "int",
    "int16": "int",
    "int8": "int",
    "Int64": "int",
    "uint64": "int",
    "uint32": "int",
    "uint16": "int",
    "uint8": "int",
    "float64": "float",
    "float32": "float",
    "object": "str",
    "string": "str",
    "bool": "bool",
    "datetime64[ns]": "datetime",
    "datetime64[ns, UTC]": "datetime",
    "timedelta64[ns]": "timedelta",
    "category": "cat",
}


def format_bytes(n: int) -> str:
    if n < 0:
        return "0 B"
    if n == 0:
        return "0 B"
    units = ["B", "KB", "MB", "GB", "TB"]
    i = int(math.log(n, 1024)) if n > 0 else 0
    i = min(i, len(units) - 1)
    size = n / (1024 ** i)
    if i == 0:
        return f"{int(size)} {units[i]}"
    return f"{size:.1f} {units[i]}"


def format_number(n: float, decimals: int = 4) -> str:
    if n is None or (isinstance(n, float) and math.isnan(n)):
        return "NaN"
    return f"{n:.{decimals}f}"


def format_shape(rows: int, cols: int) -> str:
    return f"{rows:,} rows \u00d7 {cols:,} cols"


def infer_dtype_label(dtype: str) -> str:
    return DTYPE_LABEL_MAP.get(str(dtype), str(dtype))


def validate_file_path(path: str) -> tuple[bool, str]:
    if not path or not path.strip():
        return False, "Path is empty"
    p = Path(path)
    if not p.exists():
        return False, f"File not found: {path}"
    if not p.is_file():
        return False, f"Not a file: {path}"
    if not os.access(str(p), os.R_OK):
        return False, f"File is not readable: {path}"
    ext = p.suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        return False, f"Unsupported format '{ext}'. Supported: {supported}"
    return True, ""


def truncate(text: str, max_len: int = 50) -> str:
    if len(text) <= max_len:
        return text
    return text[: max_len - 3] + "..."
