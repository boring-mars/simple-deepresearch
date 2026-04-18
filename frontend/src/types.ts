export interface ResearchTask {
  title: string;
  intent: string;
}

export interface TaskResult {
  index: number;
  summary: string;
  sources: string[];
}

export type ResearchPhase = "idle" | "planning" | "researching" | "reporting" | "done" | "error";

export interface ResearchState {
  phase: ResearchPhase;
  tasks: ResearchTask[];
  results: TaskResult[];
  currentTaskIndex: number;
  report: string;
  error: string;
}
