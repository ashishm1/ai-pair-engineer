import re
import subprocess
from collections import defaultdict


def get_unified_diff():
    """
    Returns unstaged + staged changes.
    """

    sections = []

    try:
        unstaged = subprocess.check_output(
            ["git", "diff"],
            text=True,
        )

        if unstaged.strip():
            sections.append(unstaged)

    except Exception:
        pass

    try:
        staged = subprocess.check_output(
            ["git", "diff", "--cached"],
            text=True,
        )

        if staged.strip():
            sections.append(staged)

    except Exception:
        pass

    return "\n".join(sections)


def parse_changed_lines(diff_text):
    """
    Returns:

    {
        "auth.py": {24,25,26},
        "workflow.py": {80,81}
    }
    """

    changed = defaultdict(set)

    current_file = None
    current_line = None

    file_pattern = re.compile(r"^\+\+\+ b/(.+)")

    hunk_pattern = re.compile(
        r"@@ -\d+(?:,\d+)? \+(\d+)"
        r"(?:,\d+)? @@"
    )

    for line in diff_text.splitlines():
        file_match = file_pattern.match(line)

        if file_match:
            current_file = file_match.group(1)

            continue

        hunk_match = hunk_pattern.match(line)

        if hunk_match:
            current_line = int(hunk_match.group(1))

            continue

        if current_file is None or current_line is None:
            continue

        if line.startswith("+") and not line.startswith("+++"):
            changed[current_file].add(current_line)
            current_line += 1

        elif line.startswith("-") and not line.startswith("---"):
            changed[current_file].add(current_line)

        else:
            current_line += 1

    return {k: sorted(v) for k, v in changed.items()}
