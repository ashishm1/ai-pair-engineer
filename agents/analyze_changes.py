from tools.diff_parser import get_unified_diff, parse_changed_lines
from tools.changed_symbols import get_changed_symbols


def analyze_changes(state):
    diff = get_unified_diff()
    changed_lines = parse_changed_lines(diff)
    changed_symbols = get_changed_symbols(changed_lines)

    return {
        "changed_lines": changed_lines,
        "changed_symbols": changed_symbols,
    }
