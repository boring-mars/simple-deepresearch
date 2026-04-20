from unittest.mock import AsyncMock, patch

import pytest

from app.agent.nodes.reporter import reporter_node
from app.agent.state import AgentState, ResearchTask


@pytest.mark.asyncio
async def test_reporter_node_generates_report():
    mock_llm_response = AsyncMock()
    mock_llm_response.content = "# 人工智能研究报告\n\n## 概述\n\nAI是..."

    state: AgentState = {
        "query": "什么是人工智能？",
        "tasks": [
            ResearchTask(title="AI定义", intent="了解基本定义", query="什么是人工智能 定义"),
        ],
        "current_task_index": 1,
        "task_results": [
            {
                "task": ResearchTask(title="AI定义", intent="了解基本定义", query="什么是人工智能 定义"),
                "summary": "人工智能是计算机科学的一个分支...",
                "sources": ["https://example.com/ai"],
            }
        ],
        "report": "",
    }

    with patch("app.agent.nodes.reporter.get_llm") as mock_llm:
        mock_llm.return_value.ainvoke = AsyncMock(return_value=mock_llm_response)
        result = await reporter_node(state)
        assert "report" in result
        assert "人工智能" in result["report"]
