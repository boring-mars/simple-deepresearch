# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Perplexity-like deep research app. User inputs a question, agent auto-decomposes into subtasks, searches the web via Tavily, summarizes results, and generates a structured Markdown report with citations.

## Tech Stack

- **Frontend**: TypeScript + React 18 (Vite)
- **Backend**: Python 3.12 + FastAPI
- **Agent**: LangGraph StateGraph
- **LLM**: Alibaba Bailian qwen-max (OpenAI-compatible API)
- **Search**: Tavily (extensible via SearchProvider interface)
- **Communication**: SSE (Server-Sent Events)

## Build & Run

### Backend

```bash
cd backend
source .venv/bin/activate   # venv created with uv
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm run dev   # Vite dev server on :5173, proxies /api to :8000
```

### Tests

```bash
cd backend
.venv/bin/pytest tests/ -v
```

### Environment Variables

Copy `backend/.env.example` to `backend/.env` and set:
- `DASHSCOPE_API_KEY` — Alibaba Bailian API key
- `TAVILY_API_KEY` — Tavily search API key

## Architecture

```
React SPA ←SSE→ FastAPI ←→ LangGraph StateGraph ←→ Bailian API / Tavily
```

### Agent Pipeline (3 stages)

```
START → planner → researcher(loop) → reporter → END
```

1. **Planner** (`agent/nodes/planner.py`) — Decomposes query into 3-5 subtasks (title, intent, query)
2. **Researcher** (`agent/nodes/researcher.py`) — For each subtask: search via Tavily → LLM summarize. Loops via conditional edge until all subtasks done.
3. **Reporter** (`agent/nodes/reporter.py`) — Synthesizes all subtask results into a Markdown report with citations

### Key Abstractions

- `SearchProvider` (`search/base.py`) — Abstract search interface. Add new search engines by implementing this.
- `AgentState` (`agent/state.py`) — TypedDict flowing through the graph: query, tasks, task_results, report
- SSE events: `planning`, `tasks`, `task_start`, `task_result`, `reporting`, `report`, `error`
