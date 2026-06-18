from git_tools.parsers.factory import (
    extract_symbols,
)
from tools.find_usages import find_usages


def get_changed_symbols(
    changed_lines,
):
    """
    Input:

    {
        "auth.py": [22,23,24],
        "workflow.py": [40,41]
    }

    Output:

    [
        {...login...},
        {...build_graph...}
    ]
    """

    results = []

    seen = set()

    for (
        file_path,
        lines,
    ) in changed_lines.items():
        symbols = extract_symbols(file_path)

        for line in lines:
            for symbol in symbols:
                if symbol["start_line"] <= line <= symbol["end_line"]:
                    key = (
                        file_path,
                        symbol["name"],
                    )

                    if key in seen:
                        continue

                    seen.add(key)

                    results.append(
                        {
                            "file": file_path,
                            "changed_lines": line,
                            "usage_files": find_usages(symbol["name"]),
                            **symbol,
                        }
                    )

    return results
