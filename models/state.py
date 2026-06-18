from typing import TypedDict

class ReviewState(TypedDict):
    changed_lines: dict
    changed_symbols: list
    symbol_reviews: list
    final_review: str