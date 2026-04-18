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
        yield {"event": "planning", "data": json.dumps({"status": "正在分析问题，拆分子任务..."}, ensure_ascii=False)}

        # Stream graph execution step by step
        prev_task_count = 0
        prev_result_count = 0

        async for chunk in graph.astream(initial_state, stream_mode="values"):
            state: AgentState = chunk

            # Tasks were just planned
            if state["tasks"] and prev_task_count == 0:
                prev_task_count = len(state["tasks"])
                tasks_data = [{"title": t["title"], "intent": t["intent"]} for t in state["tasks"]]
                yield {"event": "tasks", "data": json.dumps({"tasks": tasks_data}, ensure_ascii=False)}

            # A new task result arrived
            if len(state["task_results"]) > prev_result_count:
                idx = len(state["task_results"]) - 1
                tr = state["task_results"][idx]

                if idx == prev_result_count:
                    yield {
                        "event": "task_start",
                        "data": json.dumps({
                            "index": idx,
                            "total": len(state["tasks"]),
                            "title": tr["task"]["title"],
                        }, ensure_ascii=False),
                    }

                yield {
                    "event": "task_result",
                    "data": json.dumps({
                        "index": idx,
                        "summary": tr["summary"],
                        "sources": tr["sources"],
                    }, ensure_ascii=False),
                }
                prev_result_count = len(state["task_results"])

            # Report is ready
            if state["report"]:
                yield {"event": "reporting", "data": json.dumps({"status": "正在生成研究报告..."}, ensure_ascii=False)}
                yield {"event": "report", "data": json.dumps({"content": state["report"]}, ensure_ascii=False)}

    except Exception as e:
        yield {"event": "error", "data": json.dumps({"message": str(e)}, ensure_ascii=False)}


@app.post("/api/research")
async def research(request: ResearchRequest):
    return EventSourceResponse(research_stream(request.query))
