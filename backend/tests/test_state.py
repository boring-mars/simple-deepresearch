from app.agent.state import AgentState, ResearchTask, TaskResult


def test_research_task_structure():
    task = ResearchTask(
        title="AI history",
        intent="Understand origins of AI",
        query="history of artificial intelligence",
    )
    assert task.title == "AI history"


def test_task_result_structure():
    task = ResearchTask(
        title="AI history",
        intent="Understand origins",
        query="history of AI",
    )
    result: TaskResult = {
        "task": task,
        "summary": "AI began in the 1950s...",
        "sources": ["https://example.com/ai"],
        "task_index": 0,
    }
    assert result["summary"].startswith("AI began")
    assert result["sources"] == ["https://example.com/ai"]
    assert result["task_index"] == 0


def test_agent_state_has_task_index():
    state: AgentState = {
        "query": "What is AI?",
        "tasks": [],
        "task_index": 0,
        "task_results": [],
        "report": "",
    }
    assert state["query"] == "What is AI?"
    assert state["task_index"] == 0
