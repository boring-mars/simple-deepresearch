# Simple Deep Research

一个类 Perplexity 的深度研究应用：用户输入问题，Agent 自动拆分子任务、通过 Tavily 联网搜索、用大模型总结信息，最终生成带引用的结构化 Markdown 报告。

## 技术栈

- **前端**：TypeScript + React 18 + Vite
- **后端**：Python 3.12 + FastAPI
- **Agent**：LangGraph StateGraph
- **大模型**：阿里云百炼 qwen-max（OpenAI 兼容接口）
- **搜索**：Tavily（通过 `SearchProvider` 抽象接口可扩展）
- **通信**：SSE（Server-Sent Events）流式推送

## 架构

```
React SPA  ←SSE→  FastAPI  ←→  LangGraph StateGraph  ←→  百炼 / Tavily
```

Agent 流水线：

```
START → planner → researcher (loop) → reporter → END
```

1. **Planner**：把用户问题拆成 3–5 个子任务
2. **Researcher**：对每个子任务执行「Tavily 搜索 → LLM 总结」，循环直到所有子任务完成
3. **Reporter**：汇总所有子任务结果，生成带引用的 Markdown 报告

## 快速开始

### 1. 克隆仓库

```bash
git clone https://github.com/boring-mars/simple-deepresearch.git
cd simple-deepresearch
```

### 2. 配置环境变量

复制示例文件并填入你自己的 API Key：

```bash
cp backend/.env.example backend/.env
```

然后编辑 `backend/.env`：

- `DASHSCOPE_API_KEY`：[阿里云百炼](https://bailian.console.aliyun.com/) 申请
- `TAVILY_API_KEY`：[Tavily](https://tavily.com/) 申请

### 3. 启动后端

使用 [uv](https://github.com/astral-sh/uv) 创建虚拟环境并安装依赖：

```bash
cd backend
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 4. 启动前端

```bash
cd frontend
npm install
npm run dev
```

浏览器访问 http://localhost:5173 。Vite 已配置代理，`/api` 会转发到后端 8000 端口。

## 测试

```bash
cd backend
.venv/bin/pytest tests/ -v
```

## 目录结构

```
.
├── backend/
│   ├── app/
│   │   ├── agent/        # LangGraph 节点与状态定义
│   │   ├── llm/          # 大模型客户端
│   │   ├── search/       # 搜索抽象接口与 Tavily 实现
│   │   ├── main.py       # FastAPI 入口，SSE 路由
│   │   └── schemas.py    # Pydantic 数据模型
│   └── tests/
└── frontend/
    └── src/              # React 应用
```

## 扩展搜索引擎

实现 `backend/app/search/base.py` 中的 `SearchProvider` 接口即可接入其他搜索服务（如 Bing、SerpAPI 等）。

## License

MIT
