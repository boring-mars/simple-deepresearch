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

        total_tasks = 0

        async for chunk in graph.astream(initial_state, stream_mode="updates"):
            if "planner" in chunk:
                tasks = chunk["planner"]["tasks"]
                total_tasks = len(tasks)
                tasks_data = [{"title": t["title"], "intent": t["intent"]} for t in tasks]
                yield {"event": "tasks", "data": json.dumps({"tasks": tasks_data}, ensure_ascii=False)}

            elif "researcher" in chunk:
                task_results = chunk["researcher"]["task_results"]
                idx = len(task_results) - 1
                tr = task_results[idx]
                yield {
                    "event": "task_start",
                    "data": json.dumps({
                        "index": idx,
                        "total": total_tasks,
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

            elif "reporter" in chunk:
                yield {"event": "reporting", "data": json.dumps({"status": "正在生成研究报告..."}, ensure_ascii=False)}
                yield {"event": "report", "data": json.dumps({"content": chunk["reporter"]["report"]}, ensure_ascii=False)}

    except Exception as e:
        yield {"event": "error", "data": json.dumps({"message": str(e)}, ensure_ascii=False)}


@app.post("/api/research")
async def research(request: ResearchRequest):
    return EventSourceResponse(research_stream(request.query))
