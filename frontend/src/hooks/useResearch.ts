import { useState, useCallback } from "react";
import type { ResearchState, ResearchTask, TaskResult } from "../types";

const initialState: ResearchState = {
  phase: "idle",
  tasks: [],
  results: [],
  currentTaskIndex: 0,
  report: "",
  error: "",
};

export function useResearch() {
  const [state, setState] = useState<ResearchState>(initialState);

  const startResearch = useCallback(async (query: string) => {
    setState({ ...initialState, phase: "planning" });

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
            handleEvent(eventType, data, setState);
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
    setState(initialState);
  }, []);

  return { state, startResearch, reset };
}

function handleEvent(
  event: string,
  data: Record<string, unknown>,
  setState: React.Dispatch<React.SetStateAction<ResearchState>>
) {
  switch (event) {
    case "planning":
      setState((s) => ({ ...s, phase: "planning" }));
      break;
    case "tasks":
      setState((s) => ({
        ...s,
        phase: "researching",
        tasks: data.tasks as ResearchTask[],
      }));
      break;
    case "task_start":
      setState((s) => ({
        ...s,
        currentTaskIndex: data.index as number,
      }));
      break;
    case "task_result":
      setState((s) => ({
        ...s,
        results: [
          ...s.results,
          {
            index: data.index as number,
            summary: data.summary as string,
            sources: data.sources as string[],
          },
        ],
      }));
      break;
    case "reporting":
      setState((s) => ({ ...s, phase: "reporting" }));
      break;
    case "report":
      setState((s) => ({
        ...s,
        phase: "done",
        report: data.content as string,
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
