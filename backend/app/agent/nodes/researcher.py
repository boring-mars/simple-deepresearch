from langchain_core.messages import HumanMessage, SystemMessage

from app.agent.state import AgentState, TaskResult
from app.llm.client import get_llm
from app.search.tavily import TavilySearchProvider
from app.search.base import SearchProvider

SUMMARIZER_SYSTEM_PROMPT = """你是一个研究助手。根据搜索结果，针对给定的研究意图提取和总结关键信息。
请用中文回答，保持客观准确，包含具体的数据和事实。"""


def get_search_provider() -> SearchProvider:
    return TavilySearchProvider()


async def researcher_node(state: AgentState) -> dict:
    llm = get_llm()
    search = get_search_provider()

    idx = state["current_task_index"]
    task = state["tasks"][idx]

    # 搜索
    results = await search.search(task["query"])

    # 构建搜索结果文本
    search_text = "\n\n".join(
        f"来源: {r['title']} ({r['url']})\n{r['content']}" for r in results
    )

    # LLM 总结
    messages = [
        SystemMessage(content=SUMMARIZER_SYSTEM_PROMPT),
        HumanMessage(
            content=f"研究意图：{task['intent']}\n\n搜索结果：\n{search_text}"
        ),
    ]
    response = await llm.ainvoke(messages)

    sources = [r["url"] for r in results]
    task_result = TaskResult(
        task=task,
        summary=response.content,
        sources=sources,
    )

    return {
        "task_results": state["task_results"] + [task_result],
        "current_task_index": idx + 1,
    }
