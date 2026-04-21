import { useState } from "react";
import type { ResearchState, ResearchTask } from "../types";

interface Props {
  state: ResearchState;
}

const phaseLabels: Record<string, string> = {
  planning: "正在分析问题...",
  researching: "正在搜索和分析...",
  reporting: "正在生成研究报告...",
  done: "研究完成",
  error: "出错了",
};

export function ProgressPanel({ state }: Props) {
  if (state.phase === "idle") return null;

  return (
    <div className="progress-panel">
      <div className="phase-label">{phaseLabels[state.phase] || ""}</div>

      {state.phase === "planning" && state.planningContent && (
        <div className="planning-content">{state.planningContent}</div>
      )}

      {state.tasks.length > 0 && (
        <div className="task-list">
          {state.tasks.map((task, i) => (
            <TaskCard key={i} task={task} index={i} />
          ))}
        </div>
      )}

      {state.phase === "error" && (
        <div className="error-message">{state.error}</div>
      )}
    </div>
  );
}

function TaskCard({ task, index }: { task: ResearchTask; index: number }) {
  const [expanded, setExpanded] = useState(false);
  const isDone = task.status === "done";
  const isActive = task.status === "searching" || task.status === "summarizing";

  const showDetails = isActive || expanded;

  return (
    <div className={`task-item ${task.status}`}>
      <div
        className="task-header"
        onClick={() => isDone && setExpanded(!expanded)}
        style={{ cursor: isDone ? "pointer" : "default" }}
      >
        <span className="task-status">
          {isDone ? "✓" : isActive ? "⟳" : "○"}
        </span>
        <span className="task-title">{task.title}</span>
        {isDone && (
          <span className="task-expand">{expanded ? "▾" : "▸"}</span>
        )}
      </div>

      {showDetails && (
        <div className="task-details">
          {task.searchResults && task.searchResults.length > 0 && (
            <div className="task-sources">
              {task.searchResults.map((source, i) => (
                <a
                  key={i}
                  href={source.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="source-link"
                >
                  {source.title}
                </a>
              ))}
            </div>
          )}

          {task.streamingContent && (
            <div className="task-streaming">{task.streamingContent}</div>
          )}
        </div>
      )}
    </div>
  );
}
