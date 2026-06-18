from langgraph.graph import StateGraph, END
from models.state import ReviewState
from agents.analyze_changes import analyze_changes
from agents.review_symbols import review_symbols
from agents.synthesize import synthesize
from graph.router import route_changes


def build_graph():
    graph = StateGraph(ReviewState)

    graph.add_node("analyze_changes", analyze_changes)
    graph.add_node("review_symbols", review_symbols)
    graph.add_node("synthesize", synthesize)

    graph.set_entry_point("analyze_changes")

    graph.add_conditional_edges(
        "analyze_changes",
        route_changes,
        {
            "review": "review_symbols",
            "end": END,
        },
    )

    graph.add_edge("review_symbols", "synthesize")
    graph.add_edge("synthesize", END)

    return graph.compile()