from graph.workflow import (
    build_graph,
)

graph = build_graph()

result = graph.invoke({})

print(result["final_review"])
