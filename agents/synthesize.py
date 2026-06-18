from agents.llm import llm
from langchain_core.messages import HumanMessage

def synthesize(state):
    reviews = "\n\n".join(review["review"] for review in state["symbol_reviews"])

    prompt = f"""
You are a Principal Engineer.

Create a concise pull request review.

Reviews:

{reviews}

Output:

# Summary

# Risks

# Missing Tests

# Refactoring Opportunities

# Positive Feedback
"""

    result = llm.invoke([HumanMessage(content=prompt)])

    return {"final_review": result.content}
