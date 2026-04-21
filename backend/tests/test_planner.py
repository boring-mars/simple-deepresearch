from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.agent.nodes.planner import PlannerOutput, planner_node
from app.agent.state import AgentState, ResearchTask


@pytest.mark.asyncio
async def test_planner_node_returns_tasks():
    """Planner should return structured tasks from the second LLM call."""
    mock_output = PlannerOutput(tasks=[
        ResearchTask(title="AI定义", intent="了解AI的基本定义", query="什么是人工智能 定义"),
        ResearchTask(title="AI历史", intent="了解AI发展历程", query="人工智能发展历史"),
        ResearchTask(title="AI应用", intent="了解AI当前应用", query="人工智能应用领域 2024"),
    ])

    # Mock streaming analysis (first LLM call)
    mock_chunk_1 = MagicMock()
    mock_chunk_1.content = "让我分析"
    mock_chunk_2 = MagicMock()
    mock_chunk_2.content = "这个问题..."

    async def mock_astream(*args, **kwargs):
        yield mock_chunk_1
        yield mock_chunk_2

    state: AgentState = {
        "query": "什么是人工智能？",
        "tasks": [],
        "task_index": 0,
        "task_results": [],
        "report": "",
    }

    with patch("app.agent.nodes.planner.get_llm") as mock_llm:
        llm_instance = MagicMock()
        mock_llm.return_value = llm_instance

        # First call: streaming analysis
        llm_instance.astream = mock_astream

        # Second call: structured output
        mock_structured = AsyncMock(return_value=mock_output)
        llm_instance.with_structured_output.return_value.ainvoke = mock_structured

        result = await planner_node(state)
        assert "tasks" in result
        assert len(result["tasks"]) == 3
        assert result["tasks"][0].title == "AI定义"
