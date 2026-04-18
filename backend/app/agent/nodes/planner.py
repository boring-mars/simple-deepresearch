import json

from langchain_core.messages import HumanMessage, SystemMessage

from app.agent.state import AgentState, ResearchTask
from app.llm.client import get_llm

PLANNER_SYSTEM_PROMPT = """你是一个研究规划专家。给定一个研究主题，你需要将其拆分为3-5个可检索的子任务。

每个子任务必须包含：
- title: 子任务标题
- intent: 研究意图，说明为什么需要研究这个方面
- query: 用于搜索引擎的查询词

请直接返回JSON数组格式，不要包含其他内容。示例：
[
  {"title": "...", "intent": "...", "query": "..."},
  {"title": "...", "intent": "...", "query": "..."}
]"""


async def planner_node(state: AgentState) -> dict:
    llm = get_llm()
    messages = [
        SystemMessage(content=PLANNER_SYSTEM_PROMPT),
        HumanMessage(content=f"研究主题：{state['query']}"),
    ]
    response = await llm.ainvoke(messages)
    content = response.content
    # 提取 JSON（处理可能的 markdown 代码块包裹）
    if "```" in content:
        content = content.split("```")[1]
        if content.startswith("json"):
            content = content[4:]
    tasks_data = json.loads(content.strip())
    tasks: list[ResearchTask] = [
        ResearchTask(title=t["title"], intent=t["intent"], query=t["query"])
        for t in tasks_data
    ]
    return {"tasks": tasks}
