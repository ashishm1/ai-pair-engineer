from agents.llm import llm
from langchain_core.messages import HumanMessage


def review_symbols(state):
    reviews = []

    for symbol in state["changed_symbols"]:
        prompt = f"""
You are a Staff Engineer reviewing code changes.

Changed Symbol:
{symbol["name"]}

Type:
{symbol["type"]}

File:
{symbol["file"]}

Used By:
{symbol.get("usage_files", [])}

Code:
{symbol["source"]}

Provide:

1. Design Issues
2. Maintainability Concerns
3. Missing Tests
4. Refactoring Suggestions
5. Positive Note
"""

        result = llm.invoke([HumanMessage(content=prompt)])

        reviews.append(
            {
                "symbol": symbol["name"],
                "review": result.content,
            }
        )

    return {"symbol_reviews": reviews}
