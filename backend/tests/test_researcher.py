from unittest.mock import AsyncMock, patch

import pytest

from app.agent.nodes.researcher import researcher_node
from app.agent.state import AgentState, ResearchTask


@pytest.mark.asyncio
async def test_researcher_node_processes_current_task():
    mock_search_results = [
        {"title": "Result 1", "url": "https://example.com/1", "content": "Content about AI"},
        {"title": "Result 2", "url": "https://example.com/2", "content": "More about AI"},
    ]

    mock_llm_response = AsyncMock()
    mock_llm_response.content = "AI是人工智能的缩写，起源于1956年的达特茅斯会议。"

    state: AgentState = {
        "query": "什么是人工智能？",
        "tasks": [
            ResearchTask(title="AI定义", intent="了解基本定义", query="什么是人工智能 定义"),
            ResearchTask(title="AI历史", intent="了解发展历程", query="人工智能历史"),
        ],
        "current_task_index": 0,
        "task_results": [],
        "report": "",
    }

    with patch("app.agent.nodes.researcher.get_llm") as mock_llm, \
         patch("app.agent.nodes.researcher.get_search_provider") as mock_provider:
        mock_llm.return_value.ainvoke = AsyncMock(return_value=mock_llm_response)
        mock_provider.return_value.search = AsyncMock(return_value=mock_search_results)

        result = await researcher_node(state)
        assert len(result["task_results"]) == 1
        assert result["task_results"][0]["summary"] == "AI是人工智能的缩写，起源于1956年的达特茅斯会议。"
        assert result["task_results"][0]["sources"] == ["https://example.com/1", "https://example.com/2"]
        assert result["current_task_index"] == 1
