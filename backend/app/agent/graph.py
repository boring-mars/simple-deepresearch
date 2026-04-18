from langgraph.graph import StateGraph, END

from app.agent.state import AgentState
from app.agent.nodes.planner import planner_node
from app.agent.nodes.researcher import researcher_node
from app.agent.nodes.reporter import reporter_node


def should_continue_research(state: AgentState) -> str:
    """Decide whether to continue researching or move to reporting."""
    if state["current_task_index"] < len(state["tasks"]):
        return "researcher"
    return "reporter"


def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("planner", planner_node)
    graph.add_node("researcher", researcher_node)
    graph.add_node("reporter", reporter_node)

    graph.set_entry_point("planner")
    graph.add_edge("planner", "researcher")
    graph.add_conditional_edges("researcher", should_continue_research)
    graph.add_edge("reporter", END)

    return graph.compile()
