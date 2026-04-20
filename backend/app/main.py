import json
from collections.abc import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sse_starlette.sse import EventSourceResponse

from app.agent.graph import build_graph
from app.agent.state import AgentState
from app.schemas import ResearchRequest

app = FastAPI(title="Deep Research API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


async def research_stream(query: str) -> AsyncGenerator[dict, None]:
    graph = build_graph()
    initial_state: AgentState = {
        "query": query,
        "tasks": [],
        "current_task_index": 0,
        "task_results": [],
        "report": "",
    }

    try:
        total_tasks = 0
        current_idx = 0

        async for event in graph.astream_events(initial_state, version="v2"):
            kind = event["event"]
            name = event.get("name", "")

            # planner 开始 → 发送 planning 状态
            if kind == "on_chain_start" and name == "planner":
                yield {"event": "planning", "data": json.dumps({"status": "正在分析问题，拆分子任务..."}, ensure_ascii=False)}

            # planner 完成 → 发送任务列表
            elif kind == "on_chain_end" and name == "planner":
                tasks = event["data"]["output"]["tasks"]
                total_tasks = len(tasks)
                tasks_data = [{"title": t.title, "intent": t.intent} for t in tasks]
                yield {"event": "tasks", "data": json.dumps({"tasks": tasks_data}, ensure_ascii=False)}

            # researcher 开始 → 发送 task_start
            elif kind == "on_chain_start" and name == "researcher":
                state = event["data"]["input"]
                current_idx = state["current_task_index"]
                task = state["tasks"][current_idx]
                yield {
                    "event": "task_start",
                    "data": json.dumps({
                        "index": current_idx,
                        "total": total_tasks,
                        "title": task.title,
                    }, ensure_ascii=False),
                }

            # researcher 完成 → 发送 task_result
            elif kind == "on_chain_end" and name == "researcher":
                output = event["data"]["output"]
                tr = output["task_results"][-1]
                yield {
                    "event": "task_result",
                    "data": json.dumps({
                        "index": current_idx,
                        "summary": tr["summary"],
                        "sources": tr["sources"],
                    }, ensure_ascii=False),
                }

            # reporter 开始 → 发送 reporting 状态
            elif kind == "on_chain_start" and name == "reporter":
                yield {"event": "reporting", "data": json.dumps({"status": "正在生成研究报告..."}, ensure_ascii=False)}

            # reporter 完成 → 发送报告
            elif kind == "on_chain_end" and name == "reporter":
                yield {"event": "report", "data": json.dumps({"content": event["data"]["output"]["report"]}, ensure_ascii=False)}

    except Exception as e:
        yield {"event": "error", "data": json.dumps({"message": str(e)}, ensure_ascii=False)}


@app.post("/api/research")
async def research(request: ResearchRequest):
    return EventSourceResponse(research_stream(request.query))
