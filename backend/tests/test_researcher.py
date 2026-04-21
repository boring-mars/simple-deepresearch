from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.agent.nodes.researcher import researcher_node
from app.agent.state import AgentState, ResearchTask


@pytest.mark.asyncio
async def test_researcher_node_uses_task_index():
    """Researcher reads task_index (not current_task_index) and returns task_index in result."""
    mock_search_results = [
        {"title": "Result 1", "url": "https://example.com/1", "content": "Content about AI"},
        {"title": "Result 2", "url": "https://example.com/2", "content": "More about AI"},
    ]

    # Mock streaming LLM - astream returns async iterator of chunks
    mock_chunk_1 = MagicMock()
    mock_chunk_1.content = "AI是人工智能"
    mock_chunk_2 = MagicMock()
    mock_chunk_2.content = "的缩写。"

    async def mock_astream(*args, **kwargs):
        yield mock_chunk_1
        yield mock_chunk_2

    state: AgentState = {
        "query": "什么是人工智能？",
        "tasks": [
            ResearchTask(title="AI定义", intent="了解基本定义", query="什么是人工智能 定义"),
            ResearchTask(title="AI历史", intent="了解发展历程", query="人工智能历史"),
        ],
        "task_index": 1,  # Process second task
        "task_results": [],
        "report": "",
    }

    with patch("app.agent.nodes.researcher.get_llm") as mock_llm, \
         patch("app.agent.nodes.researcher.get_search_provider") as mock_provider, \
         patch("app.agent.nodes.researcher.dispatch_custom_event") as mock_dispatch:
        mock_llm.return_value.astream = mock_astream
        mock_provider.return_value.search = AsyncMock(return_value=mock_search_results)

        result = await researcher_node(state)

        # Should process tasks[1] (AI历史)
        assert len(result["task_results"]) == 1
        assert result["task_results"][0]["task_index"] == 1
        assert result["task_results"][0]["summary"] == "AI是人工智能的缩写。"
        assert result["task_results"][0]["sources"] == ["https://example.com/1", "https://example.com/2"]

        # Should dispatch search_results custom event
        mock_dispatch.assert_called_once()
        call_args = mock_dispatch.call_args
        assert call_args[0][0] == "search_results"
        assert call_args[0][1]["task_index"] == 1
        assert len(call_args[0][1]["sources"]) == 2


@pytest.mark.asyncio
async def test_researcher_node_no_current_task_index_in_output():
    """Researcher should NOT return current_task_index (old sequential field)."""
    mock_search_results = [
        {"title": "R1", "url": "https://example.com/1", "content": "content"},
    ]

    mock_chunk = MagicMock()
    mock_chunk.content = "Summary."

    async def mock_astream(*args, **kwargs):
        yield mock_chunk

    state: AgentState = {
        "query": "test",
        "tasks": [ResearchTask(title="T1", intent="I1", query="Q1")],
        "task_index": 0,
        "task_results": [],
        "report": "",
    }

    with patch("app.agent.nodes.researcher.get_llm") as mock_llm, \
         patch("app.agent.nodes.researcher.get_search_provider") as mock_provider, \
         patch("app.agent.nodes.researcher.dispatch_custom_event"):
        mock_llm.return_value.astream = mock_astream
        mock_provider.return_value.search = AsyncMock(return_value=mock_search_results)

        result = await researcher_node(state)
        assert "current_task_index" not in result
