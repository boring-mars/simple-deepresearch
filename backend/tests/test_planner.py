from unittest.mock import AsyncMock, patch

import pytest

from app.agent.nodes.planner import PlannerOutput, planner_node
from app.agent.state import AgentState, ResearchTask


@pytest.mark.asyncio
async def test_planner_node_returns_tasks():
    mock_output = PlannerOutput(tasks=[
        ResearchTask(title="AI定义", intent="了解AI的基本定义", query="什么是人工智能 定义"),
        ResearchTask(title="AI历史", intent="了解AI发展历程", query="人工智能发展历史"),
        ResearchTask(title="AI应用", intent="了解AI当前应用", query="人工智能应用领域 2024"),
    ])

    with patch("app.agent.nodes.planner.get_llm") as mock_llm:
        mock_structured = AsyncMock(return_value=mock_output)
        mock_llm.return_value.with_structured_output.return_value.ainvoke = mock_structured

        state: AgentState = {
            "query": "什么是人工智能？",
            "tasks": [],
            "current_task_index": 0,
            "task_results": [],
            "report": "",
        }

        result = await planner_node(state)
        assert "tasks" in result
        assert len(result["tasks"]) == 3
        assert result["tasks"][0].title == "AI定义"
        assert result["tasks"][0].intent == "了解AI的基本定义"
        assert result["tasks"][0].query == "什么是人工智能 定义"
