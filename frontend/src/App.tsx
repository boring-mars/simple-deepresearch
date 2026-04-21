import { useResearch } from "./hooks/useResearch";
import { SearchInput } from "./components/SearchInput";
import { ProgressPanel } from "./components/ProgressPanel";
import { ReportView } from "./components/ReportView";
import "./App.css";

function App() {
  const { state, startResearch, reset } = useResearch();
  const isRunning = !["idle", "done", "error"].includes(state.phase);

  return (
    <div className="app">
      <h1>Deep Research</h1>
      <p className="subtitle">AI-powered deep research, one question at a time</p>
      <SearchInput onSubmit={startResearch} disabled={isRunning} />
      {state.phase === "done" && (
        <button className="reset-button" onClick={reset}>
          新的研究
        </button>
      )}
      <ProgressPanel state={state} />
      <ReportView content={state.report} streamingContent={state.streamingReport} />
    </div>
  );
}

export default App;
