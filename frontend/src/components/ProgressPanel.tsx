import type { ResearchState } from "../types";

interface Props {
  state: ResearchState;
}

const phaseLabels: Record<string, string> = {
  planning: "正在分析问题，拆分子任务...",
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

      {state.tasks.length > 0 && (
        <div className="task-list">
          {state.tasks.map((task, i) => {
            const isDone = i < state.results.length;
            const isCurrent = i === state.currentTaskIndex && state.phase === "researching" && !isDone;
            return (
              <div key={i} className={`task-item ${isDone ? "done" : ""} ${isCurrent ? "current" : ""}`}>
                <span className="task-status">
                  {isDone ? "✓" : isCurrent ? "⟳" : "○"}
                </span>
                <span className="task-title">{task.title}</span>
              </div>
            );
          })}
        </div>
      )}

      {state.phase === "error" && (
        <div className="error-message">{state.error}</div>
      )}
    </div>
  );
}
