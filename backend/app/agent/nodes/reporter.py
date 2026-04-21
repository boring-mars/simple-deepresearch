from langchain_core.messages import HumanMessage, SystemMessage

from app.agent.state import AgentState
from app.llm.client import get_llm

REPORTER_SYSTEM_PROMPT = """你是一个研究报告撰写专家。根据多个子任务的研究结果，整合生成一份结构化的Markdown研究报告。

报告格式要求：
1. 标题（# 级别）
2. 概述（简要回答用户的原始问题）
3. 详细分析（每个子主题一个 ## 小节）
4. 总结
5. 参考文献（列出所有来源URL）

要求：
- 语言流畅，逻辑清晰
- 引用来源时使用 [来源标题](URL) 格式
- 确保报告完整回答用户的原始问题"""


async def reporter_node(state: AgentState) -> dict:
    llm = get_llm()

    # Build research results summary
    results_text = ""
    all_sources: list[str] = []
    for tr in state["task_results"]:
        results_text += f"### {tr['task'].title}\n{tr['summary']}\n\n"
        all_sources.extend(tr["sources"])

    # Deduplicate sources
    unique_sources = list(dict.fromkeys(all_sources))
    sources_text = "\n".join(f"- {url}" for url in unique_sources)

    messages = [
        SystemMessage(content=REPORTER_SYSTEM_PROMPT),
        HumanMessage(
            content=(
                f"用户原始问题：{state['query']}\n\n"
                f"研究结果：\n{results_text}\n"
                f"所有参考来源：\n{sources_text}"
            )
        ),
    ]

    # Stream report generation (tokens captured by astream_events)
    full_content = ""
    async for chunk in llm.astream(messages):
        full_content += chunk.content

    return {"report": full_content}
