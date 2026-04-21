from unittest.mock import MagicMock, patch

import pytest

from app.agent.nodes.reporter import reporter_node
from app.agent.state import AgentState, ResearchTask


@pytest.mark.asyncio
async def test_reporter_node_generates_report():
    mock_chunk_1 = MagicMock()
    mock_chunk_1.content = "# 研究报告\n\n"
    mock_chunk_2 = MagicMock()
    mock_chunk_2.content = "人工智能是..."

    async def mock_astream(*args, **kwargs):
        yield mock_chunk_1
        yield mock_chunk_2

    state: AgentState = {
        "query": "什么是人工智能？",
        "tasks": [
            ResearchTask(title="AI定义", intent="了解定义", query="什么是AI"),
        ],
        "task_index": 0,
        "task_results": [
            {
                "task": ResearchTask(title="AI定义", intent="了解定义", query="什么是AI"),
                "summary": "AI是人工智能的缩写。",
                "sources": ["https://example.com/ai"],
                "task_index": 0,
            }
        ],
        "report": "",
    }

    with patch("app.agent.nodes.reporter.get_llm") as mock_llm:
        mock_llm.return_value.astream = mock_astream

        result = await reporter_node(state)
        assert "report" in result
        assert result["report"] == "# 研究报告\n\n人工智能是..."
