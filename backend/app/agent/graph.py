from langgraph.graph import StateGraph, END
from langgraph.types import Send

from app.agent.state import AgentState
from app.agent.nodes.planner import planner_node
from app.agent.nodes.researcher import researcher_node
from app.agent.nodes.reporter import reporter_node


def fan_out_to_researchers(state: AgentState) -> list[Send]:
    """After planning, send each task to a parallel researcher instance."""
    return [
        Send("researcher", {**state, "task_index": i})
        for i, task in enumerate(state["tasks"])
    ]


def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("planner", planner_node)
    graph.add_node("researcher", researcher_node)
    graph.add_node("reporter", reporter_node)

    graph.set_entry_point("planner")
    graph.add_conditional_edges("planner", fan_out_to_researchers)
    graph.add_edge("researcher", "reporter")
    graph.add_edge("reporter", END)

    return graph.compile()
