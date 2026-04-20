import operator
from typing import Annotated, TypedDict

from pydantic import BaseModel, Field


class ResearchTask(BaseModel):
    title: str = Field(description="子任务标题")
    intent: str = Field(description="研究意图，说明为什么需要研究这个方面")
    query: str = Field(description="用于搜索引擎的查询词")


class TaskResult(TypedDict):
    task: ResearchTask
    summary: str
    sources: list[str]


class AgentState(TypedDict):
    query: str
    tasks: list[ResearchTask]
    current_task_index: Annotated[int, operator.add]
    task_results: Annotated[list[TaskResult], operator.add]
    report: str
