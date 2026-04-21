from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, Field

from app.agent.state import AgentState, ResearchTask
from app.llm.client import get_llm

PLANNER_ANALYSIS_PROMPT = """你是一个研究规划专家。给定一个研究主题，先分析这个问题涉及哪些方面，用户可能想了解什么。
请用中文简要分析（2-3句话），不要列出具体任务。"""

PLANNER_SYSTEM_PROMPT = """你是一个研究规划专家。给定一个研究主题，你需要将其拆分为3-5个可检索的子任务。"""


class PlannerOutput(BaseModel):
    tasks: list[ResearchTask] = Field(description="拆分出的子任务列表，3-5个")


async def planner_node(state: AgentState) -> dict:
    llm = get_llm()

    # Step 1: Stream analysis process (tokens captured by astream_events)
    analysis_messages = [
        SystemMessage(content=PLANNER_ANALYSIS_PROMPT),
        HumanMessage(content=f"研究主题：{state['query']}"),
    ]
    async for _chunk in llm.astream(analysis_messages):
        pass  # tokens automatically emitted via astream_events

    # Step 2: Structured output for task list (non-streaming)
    structured_llm = llm.with_structured_output(PlannerOutput)
    messages = [
        SystemMessage(content=PLANNER_SYSTEM_PROMPT),
        HumanMessage(content=f"研究主题：{state['query']}"),
    ]
    result = await structured_llm.ainvoke(messages)

    return {"tasks": result.tasks}
