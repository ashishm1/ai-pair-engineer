import subprocess
from pathlib import Path


def find_usages(symbol):

    try:
        output = subprocess.check_output(
            [
                "rg",
                "-l",
                symbol,
                ".",
            ],
            text=True,
            encoding="utf-8",
        )

        return output.splitlines()

    except Exception:
        # Fallback to pure Python search when rg is not available
        usages = []

        ignored_dirs = {
            ".git",
            ".venv",
            "__pycache__",
            ".idea",
            ".ruff_cache",
            "node_modules",
        }

        try:
            for path in Path(".").rglob("*"):
                if path.is_file():
                    if any(part in ignored_dirs for part in path.parts):
                        continue

                    try:
                        content = path.read_text(
                            encoding="utf-8",
                            errors="ignore",
                        )

                        if symbol in content:
                            usages.append(str(path.as_posix()))

                    except Exception:
                        pass

            return usages

        except Exception as e:
            print(f"find_usages pure Python fallback failed: {e}")

            return []
