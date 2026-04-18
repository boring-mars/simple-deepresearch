# 深度研究 App 设计文档

## 概述

类 Perplexity 的深度研究应用。用户输入问题，agent 自动拆分子问题、联网搜索、整合分析，生成带引用来源的结构化 Markdown 研究报告。

## 技术栈

| 层 | 技术 |
|---|------|
| 前端 | TypeScript + React（Vite） |
| 后端 | Python + FastAPI |
| Agent | LangGraph（StateGraph） |
| LLM | 阿里百炼平台 qwen-max（OpenAI 兼容接口） |
| 搜索 | Tavily（可扩展） |
| 通信 | SSE（Server-Sent Events） |

## 架构

```
React SPA ←SSE→ FastAPI ←→ LangGraph StateGraph ←→ 百炼 API / Tavily
```

单体架构，单用户，无登录，无历史记录持久化。

## Agent 流程（三阶段）

```
START → planner → researcher(循环) → reporter → END
```

### 1. Planner（规划）

- 输入：用户原始问题
- 职责：将问题拆分为 3-5 个可检索的子任务
- 输出：`list[ResearchTask]`，每个含 title、intent、query
- 模型：qwen-max

### 2. Researcher（执行）

- 对每个子任务循环执行：
  1. 调用 SearchProvider 搜索
  2. LLM 总结搜索结果，提取关键信息和来源 URL
- 输出：`list[TaskResult]`，每个含 summary 和 sources

### 3. Reporter（报告）

- 输入：所有子任务的总结结果
- 职责：整合生成结构化 Markdown 报告
- 输出格式：标题、概述、详细分析各子主题、总结、参考文献链接

## 状态定义

```python
class ResearchTask(TypedDict):
    title: str       # 子任务标题
    intent: str      # 研究意图
    query: str       # 搜索查询词

class TaskResult(TypedDict):
    task: ResearchTask
    summary: str         # 总结
    sources: list[str]   # 来源 URL

class AgentState(TypedDict):
    query: str                      # 用户原始问题
    tasks: list[ResearchTask]       # 子任务列表
    current_task_index: int         # 当前子任务索引
    task_results: list[TaskResult]  # 子任务结果
    report: str                     # 最终报告
```

## 搜索抽象

```python
class SearchProvider(ABC):
    @abstractmethod
    async def search(self, query: str, max_results: int = 5) -> list[SearchResult]: ...

class SearchResult(TypedDict):
    title: str
    url: str
    content: str
```

Tavily 作为默认实现。新增搜索源只需实现 `SearchProvider` 接口。

## SSE 事件协议

| event | data | 说明 |
|-------|------|------|
| `planning` | `{"status": "..."}` | 规划阶段开始 |
| `tasks` | `{"tasks": [...]}` | 规划完成，返回子任务列表 |
| `task_start` | `{"index": 0, "total": 4, "title": "..."}` | 开始执行某子任务 |
| `task_result` | `{"index": 0, "summary": "...", "sources": [...]}` | 子任务完成 |
| `reporting` | `{"status": "..."}` | 报告生成开始 |
| `report` | `{"content": "# ..."}` | 最终报告（完整 Markdown） |
| `error` | `{"message": "..."}` | 错误信息 |

## API

```
POST /api/research
Content-Type: application/json
{"query": "..."}

Response: text/event-stream (SSE)
```

## 后端项目结构

```
backend/
  app/
    main.py                # FastAPI 入口，SSE endpoint
    schemas.py             # Pydantic 模型
    agent/
      graph.py             # LangGraph StateGraph 定义
      state.py             # AgentState
      nodes/
        planner.py         # 规划节点
        researcher.py      # 执行节点
        reporter.py        # 报告节点
    search/
      base.py              # SearchProvider 抽象
      tavily.py            # Tavily 实现
    llm/
      client.py            # 百炼 API 封装
  requirements.txt
  .env.example             # DASHSCOPE_API_KEY, TAVILY_API_KEY
```

## 前端项目结构

```
frontend/
  src/
    App.tsx                # 主组件，组合三个子组件
    components/
      SearchInput.tsx      # 搜索输入框 + 按钮
      ProgressPanel.tsx    # 研究进度（阶段 + 子任务进度）
      ReportView.tsx       # Markdown 报告渲染
    hooks/
      useResearch.ts       # SSE 连接 + 状态管理
    types.ts               # TypeScript 类型定义
  package.json
  vite.config.ts           # 含 proxy 到后端
```

## 前端页面布局

```
┌──────────────────────────────────┐
│  输入框 + 搜索按钮               │
├──────────────────────────────────┤
│  进度面板（阶段 + 子任务进度条）   │
├──────────────────────────────────┤
│  报告展示区（Markdown 渲染）      │
└──────────────────────────────────┘
```

单页应用，无路由。前端核心逻辑：
1. 用户输入问题，POST 发起研究
2. 通过 EventSource 监听 SSE 事件，更新 UI 状态
3. 用 react-markdown 渲染最终报告

## 百炼 API 集成

百炼提供 OpenAI 兼容接口，使用 `openai` Python SDK：

```python
from openai import AsyncOpenAI

client = AsyncOpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)
```

LangGraph 中通过 `ChatOpenAI` 包装：

```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    model="qwen-max",
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)
```

## 环境变量

| 变量 | 说明 |
|------|------|
| `DASHSCOPE_API_KEY` | 阿里百炼 API Key |
| `TAVILY_API_KEY` | Tavily 搜索 API Key |
