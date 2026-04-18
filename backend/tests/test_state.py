from app.agent.state import AgentState, ResearchTask, TaskResult


def test_research_task_structure():
    task: ResearchTask = {
        "title": "AI history",
        "intent": "Understand origins of AI",
        "query": "history of artificial intelligence",
    }
    assert task["title"] == "AI history"


def test_task_result_structure():
    task: ResearchTask = {
        "title": "AI history",
        "intent": "Understand origins",
        "query": "history of AI",
    }
    result: TaskResult = {
        "task": task,
        "summary": "AI began in the 1950s...",
        "sources": ["https://example.com/ai"],
    }
    assert result["summary"].startswith("AI began")
    assert len(result["sources"]) == 1


def test_agent_state_defaults():
    state: AgentState = {
        "query": "What is AI?",
        "tasks": [],
        "current_task_index": 0,
        "task_results": [],
        "report": "",
    }
    assert state["query"] == "What is AI?"
    assert state["tasks"] == []
