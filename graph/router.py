def route_changes(state):

    changed_symbols = state.get(
        "changed_symbols",
        [],
    )

    if not changed_symbols:
        return "end"

    return "review"
