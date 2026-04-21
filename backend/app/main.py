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
        "task_index": 0,
        "task_results": [],
        "report": "",
    }

    # Track researcher run_id -> task_index mapping
    researcher_runs: dict[str, int] = {}

    try:
        async for event in graph.astream_events(initial_state, version="v2"):
            kind = event["event"]
            name = event.get("name", "")
            metadata = event.get("metadata", {})
            node_name = metadata.get("langgraph_node", "")

            # Planner start
            if kind == "on_chain_start" and name == "planner":
                yield {
                    "event": "planning",
                    "data": json.dumps(
                        {"status": "正在分析问题，拆分子任务..."},
                        ensure_ascii=False,
                    ),
                }

            # Planner LLM token stream (analysis phase)
            elif kind == "on_chat_model_stream" and node_name == "planner":
                chunk = event["data"]["chunk"]
                content = chunk.content if hasattr(chunk, "content") else ""
                if content:
                    yield {
                        "event": "planning_token",
                        "data": json.dumps({"token": content}, ensure_ascii=False),
                    }

            # Planner end -> emit task list
            elif kind == "on_chain_end" and name == "planner":
                output = event["data"]["output"]
                if "tasks" in output and output["tasks"]:
                    tasks = output["tasks"]
                    tasks_data = [
                        {"title": t.title, "intent": t.intent} for t in tasks
                    ]
                    yield {
                        "event": "tasks",
                        "data": json.dumps(
                            {"tasks": tasks_data}, ensure_ascii=False
                        ),
                    }

            # Researcher start -> track run_id and emit task_start
            elif kind == "on_chain_start" and name == "researcher":
                run_id = event["run_id"]
                input_data = event["data"].get("input", {})
                task_index = input_data.get("task_index", -1)
                researcher_runs[run_id] = task_index
                if task_index >= 0:
                    task = input_data["tasks"][task_index]
                    yield {
                        "event": "task_start",
                        "data": json.dumps(
                            {"index": task_index, "title": task.title},
                            ensure_ascii=False,
                        ),
                    }

            # Custom event: search results
            elif kind == "on_custom_event" and name == "search_results":
                yield {
                    "event": "search_results",
                    "data": json.dumps(event["data"], ensure_ascii=False),
                }

            # Researcher LLM token stream
            elif kind == "on_chat_model_stream" and node_name == "researcher":
                chunk = event["data"]["chunk"]
                content = chunk.content if hasattr(chunk, "content") else ""
                if content:
                    # Find task_index via parent_ids
                    task_index = -1
                    for pid in event.get("parent_ids", []):
                        if pid in researcher_runs:
                            task_index = researcher_runs[pid]
                            break
                    if task_index >= 0:
                        yield {
                            "event": "task_token",
                            "data": json.dumps(
                                {"index": task_index, "token": content},
                                ensure_ascii=False,
                            ),
                        }

            # Researcher end -> emit task_result
            elif kind == "on_chain_end" and name == "researcher":
                output = event["data"]["output"]
                if "task_results" in output and output["task_results"]:
                    tr = output["task_results"][-1]
                    yield {
                        "event": "task_result",
                        "data": json.dumps(
                            {
                                "index": tr["task_index"],
                                "summary": tr["summary"],
                                "sources": tr["sources"],
                            },
                            ensure_ascii=False,
                        ),
                    }

            # Reporter start
            elif kind == "on_chain_start" and name == "reporter":
                yield {
                    "event": "reporting",
                    "data": json.dumps(
                        {"status": "正在生成研究报告..."}, ensure_ascii=False
                    ),
                }

            # Reporter LLM token stream
            elif kind == "on_chat_model_stream" and node_name == "reporter":
                chunk = event["data"]["chunk"]
                content = chunk.content if hasattr(chunk, "content") else ""
                if content:
                    yield {
                        "event": "report_token",
                        "data": json.dumps(
                            {"token": content}, ensure_ascii=False
                        ),
                    }

            # Reporter end -> emit full report
            elif kind == "on_chain_end" and name == "reporter":
                output = event["data"]["output"]
                if "report" in output:
                    yield {
                        "event": "report",
                        "data": json.dumps(
                            {"content": output["report"]}, ensure_ascii=False
                        ),
                    }

    except Exception as e:
        yield {
            "event": "error",
            "data": json.dumps({"message": str(e)}, ensure_ascii=False),
        }


@app.post("/api/research")
async def research(request: ResearchRequest):
    return EventSourceResponse(research_stream(request.query))
