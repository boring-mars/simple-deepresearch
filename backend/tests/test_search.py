import pytest
from unittest.mock import patch, MagicMock
from app.search.base import SearchProvider, SearchResult
from app.search.tavily import TavilySearchProvider


def test_search_result_structure():
    result: SearchResult = {
        "title": "Test",
        "url": "https://example.com",
        "content": "Test content",
    }
    assert result["title"] == "Test"
    assert result["url"] == "https://example.com"


def test_tavily_provider_is_search_provider():
    with patch("app.search.tavily.AsyncTavilyClient", return_value=MagicMock()):
        provider = TavilySearchProvider()
    assert isinstance(provider, SearchProvider)
