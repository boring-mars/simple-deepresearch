from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, Field

from app.agent.state import AgentState, ResearchTask
from app.llm.client import get_llm

PLANNER_SYSTEM_PROMPT = """你是一个研究规划专家。给定一个研究主题，你需要将其拆分为3-5个可检索的子任务。"""


class PlannerOutput(BaseModel):
    tasks: list[ResearchTask] = Field(description="拆分出的子任务列表，3-5个")


async def planner_node(state: AgentState) -> dict:
    llm = get_llm()
    structured_llm = llm.with_structured_output(PlannerOutput)
    messages = [
        SystemMessage(content=PLANNER_SYSTEM_PROMPT),
        HumanMessage(content=f"研究主题：{state['query']}"),
    ]
    result = await structured_llm.ainvoke(messages)
    return {"tasks": result.tasks}
