from typing import TypedDict


class ResearchTask(TypedDict):
    title: str
    intent: str
    query: str


class TaskResult(TypedDict):
    task: ResearchTask
    summary: str
    sources: list[str]


class AgentState(TypedDict):
    query: str
    tasks: list[ResearchTask]
    current_task_index: int
    task_results: list[TaskResult]
    report: str
