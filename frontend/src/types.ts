export interface ResearchTask {
  title: string;
  intent: string;
  status: "pending" | "searching" | "summarizing" | "done";
  searchResults?: { title: string; url: string }[];
  streamingContent?: string;
}

export interface TaskResult {
  index: number;
  summary: string;
  sources: string[];
}

export type ResearchPhase =
  | "idle"
  | "planning"
  | "researching"
  | "reporting"
  | "done"
  | "error";

export interface ResearchState {
  phase: ResearchPhase;
  tasks: ResearchTask[];
  results: TaskResult[];
  report: string;
  streamingReport: string;
  planningContent: string;
  error: string;
}
