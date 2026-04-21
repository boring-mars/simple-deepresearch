import asyncio

from langchain_core.callbacks import dispatch_custom_event
from langchain_core.messages import HumanMessage, SystemMessage

from app.agent.state import AgentState, TaskResult
from app.llm.client import get_llm
from app.search.tavily import TavilySearchProvider
from app.search.base import SearchProvider

SUMMARIZER_SYSTEM_PROMPT = """你是一个研究助手。根据搜索结果，针对给定的研究意图提取和总结关键信息。
请用中文回答，保持客观准确，包含具体的数据和事实。"""

_semaphore = asyncio.Semaphore(3)


def get_search_provider() -> SearchProvider:
    return TavilySearchProvider()


async def researcher_node(state: AgentState) -> dict:
    async with _semaphore:
        llm = get_llm()
        search = get_search_provider()

        idx = state["task_index"]
        task = state["tasks"][idx]

        # Search
        results = await search.search(task.query)

        # Dispatch search results to frontend via custom event
        dispatch_custom_event("search_results", {
            "task_index": idx,
            "sources": [{"title": r["title"], "url": r["url"]} for r in results],
        })

        # Build search text for LLM context
        search_text = "\n\n".join(
            f"来源: {r['title']} ({r['url']})\n{r['content']}" for r in results
        )

        # Stream LLM summary (tokens captured by astream_events automatically)
        messages = [
            SystemMessage(content=SUMMARIZER_SYSTEM_PROMPT),
            HumanMessage(
                content=f"研究意图：{task.intent}\n\n搜索结果：\n{search_text}"
            ),
        ]

        full_content = ""
        async for chunk in llm.astream(messages):
            full_content += chunk.content

        sources = [r["url"] for r in results]
        task_result: TaskResult = {
            "task": task,
            "summary": full_content,
            "sources": sources,
            "task_index": idx,
        }

        return {"task_results": [task_result]}
