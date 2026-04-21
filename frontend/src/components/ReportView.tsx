import ReactMarkdown from "react-markdown";

interface Props {
  content: string;
  streamingContent: string;
}

export function ReportView({ content, streamingContent }: Props) {
  const displayContent = content || streamingContent;
  if (!displayContent) return null;

  return (
    <div className="report-view">
      <ReactMarkdown>{displayContent}</ReactMarkdown>
      {streamingContent && !content && <span className="cursor-blink">▊</span>}
    </div>
  );
}
