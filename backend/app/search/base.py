from abc import ABC, abstractmethod
from typing import TypedDict


class SearchResult(TypedDict):
    title: str
    url: str
    content: str


class SearchProvider(ABC):
    @abstractmethod
    async def search(self, query: str, max_results: int = 5) -> list[SearchResult]:
        ...
