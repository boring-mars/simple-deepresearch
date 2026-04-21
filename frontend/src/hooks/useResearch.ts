import { useState, useCallback, useRef } from "react";
import type { ResearchState, ResearchTask, TaskResult } from "../types";

const initialState: ResearchState = {
  phase: "idle",
  tasks: [],
  results: [],
  report: "",
  streamingReport: "",
  planningContent: "",
  error: "",
};

export function useResearch() {
  const [state, setState] = useState<ResearchState>(initialState);
  const rafId = useRef<number>(0);
  const pendingTokens = useRef<Map<string, string>>(new Map());

  function scheduleFlush() {
    if (rafId.current) return;
    rafId.current = requestAnimationFrame(() => {
      rafId.current = 0;
      const tokens = new Map(pendingTokens.current);
      pendingTokens.current.clear();

      setState((s) => {
        let next = s;

        const planningToken = tokens.get("planning");
        if (planningToken) {
          next = { ...next, planningContent: next.planningContent + planningToken };
        }

        const reportToken = tokens.get("report");
        if (reportToken) {
          next = { ...next, streamingReport: next.streamingReport + reportToken };
        }

        let tasksUpdated = false;
        const newTasks = [...next.tasks];
        for (const [key, token] of tokens) {
          if (key.startsWith("task_")) {
            const idx = parseInt(key.slice(5), 10);
            if (idx >= 0 && idx < newTasks.length) {
              newTasks[idx] = {
                ...newTasks[idx],
                streamingContent: (newTasks[idx].streamingContent || "") + token,
              };
              tasksUpdated = true;
            }
          }
        }
        if (tasksUpdated) {
          next = { ...next, tasks: newTasks };
        }

        return next;
      });
    });
  }

  const startResearch = useCallback(async (query: string) => {
    setState({ ...initialState, phase: "planning" });
    pendingTokens.current.clear();

    try {
      const response = await fetch("/api/research", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query }),
      });

      if (!response.ok || !response.body) {
        setState((s) => ({ ...s, phase: "error", error: "请求失败" }));
        return;
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n");
        buffer = lines.pop() || "";

        let eventType = "";
        for (const line of lines) {
          if (line.startsWith("event:")) {
            eventType = line.slice(6).trim();
          } else if (line.startsWith("data:") && eventType) {
            const data = JSON.parse(line.slice(5).trim());
            handleEvent(eventType, data, setState, pendingTokens, scheduleFlush);
            eventType = "";
          }
        }
      }
    } catch (err) {
      setState((s) => ({
        ...s,
        phase: "error",
        error: err instanceof Error ? err.message : "未知错误",
      }));
    }
  }, []);

  const reset = useCallback(() => {
    if (rafId.current) cancelAnimationFrame(rafId.current);
    rafId.current = 0;
    pendingTokens.current.clear();
    setState(initialState);
  }, []);

  return { state, startResearch, reset };
}

function handleEvent(
  event: string,
  data: Record<string, unknown>,
  setState: React.Dispatch<React.SetStateAction<ResearchState>>,
  pendingTokens: React.MutableRefObject<Map<string, string>>,
  scheduleFlush: () => void
) {
  switch (event) {
    case "planning":
      setState((s) => ({ ...s, phase: "planning" }));
      break;

    case "planning_token": {
      const current = pendingTokens.current.get("planning") || "";
      pendingTokens.current.set("planning", current + (data.token as string));
      scheduleFlush();
      break;
    }

    case "tasks":
      setState((s) => ({
        ...s,
        phase: "researching",
        tasks: (data.tasks as { title: string; intent: string }[]).map((t) => ({
          ...t,
          status: "pending" as const,
        })),
      }));
      break;

    case "task_start":
      setState((s) => {
        const tasks = [...s.tasks];
        const idx = data.index as number;
        if (idx < tasks.length) {
          tasks[idx] = { ...tasks[idx], status: "searching" };
        }
        return { ...s, tasks };
      });
      break;

    case "search_results":
      setState((s) => {
        const tasks = [...s.tasks];
        const idx = data.task_index as number;
        if (idx < tasks.length) {
          tasks[idx] = {
            ...tasks[idx],
            status: "summarizing",
            searchResults: data.sources as { title: string; url: string }[],
          };
        }
        return { ...s, tasks };
      });
      break;

    case "task_token": {
      const idx = data.index as number;
      const key = `task_${idx}`;
      const current = pendingTokens.current.get(key) || "";
      pendingTokens.current.set(key, current + (data.token as string));
      scheduleFlush();
      break;
    }

    case "task_result":
      setState((s) => {
        const tasks = [...s.tasks];
        const idx = data.index as number;
        if (idx < tasks.length) {
          tasks[idx] = { ...tasks[idx], status: "done", streamingContent: data.summary as string };
        }
        return {
          ...s,
          tasks,
          results: [
            ...s.results,
            {
              index: idx,
              summary: data.summary as string,
              sources: data.sources as string[],
            },
          ],
        };
      });
      break;

    case "reporting":
      setState((s) => ({ ...s, phase: "reporting" }));
      break;

    case "report_token": {
      const current = pendingTokens.current.get("report") || "";
      pendingTokens.current.set("report", current + (data.token as string));
      scheduleFlush();
      break;
    }

    case "report":
      setState((s) => ({
        ...s,
        phase: "done",
        report: data.content as string,
        streamingReport: "",
      }));
      break;

    case "error":
      setState((s) => ({
        ...s,
        phase: "error",
        error: data.message as string,
      }));
      break;
  }
}
