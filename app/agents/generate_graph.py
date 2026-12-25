from app.agents.graph import graph

png = graph.get_graph().draw_mermaid_png()

with open("langgraph_workflow.png", "wb") as f:
    f.write(png)

print("Workflow graph generated!")
