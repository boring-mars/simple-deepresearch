import os

from dotenv import load_dotenv
from tavily import AsyncTavilyClient

from app.search.base import SearchProvider, SearchResult

load_dotenv()


class TavilySearchProvider(SearchProvider):
    def __init__(self) -> None:
        self.client = AsyncTavilyClient(api_key=os.getenv("TAVILY_API_KEY", ""))

    async def search(self, query: str, max_results: int = 5) -> list[SearchResult]:
        response = await self.client.search(query=query, max_results=max_results)
        return [
            SearchResult(
                title=r.get("title", ""),
                url=r.get("url", ""),
                content=r.get("content", ""),
            )
            for r in response.get("results", [])
        ]
