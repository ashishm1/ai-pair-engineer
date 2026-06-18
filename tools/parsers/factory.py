from pathlib import Path

from .python_parser import (
    extract_symbols as py_symbols,
)

from .typescript_parser import (
    extract_symbols as ts_symbols,
)

from .javascript_parser import (
    extract_symbols as js_symbols,
)


def extract_symbols(file_path):

    suffix = Path(file_path).suffix.lower()

    if suffix == ".py":
        return py_symbols(file_path)

    if suffix in (
        ".ts",
        ".tsx",
    ):
        return ts_symbols(file_path)

    if suffix in (
        ".js",
        ".jsx",
    ):
        return js_symbols(file_path)

    return []
