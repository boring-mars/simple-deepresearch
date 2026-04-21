import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

interface Props {
  content: string;
  streamingContent: string;
}

export function ReportView({ content, streamingContent }: Props) {
  const displayContent = content || streamingContent;
  if (!displayContent) return null;

  return (
    <div className="report-view">
      <ReactMarkdown remarkPlugins={[remarkGfm]}>{displayContent}</ReactMarkdown>
      {streamingContent && !content && <span className="cursor-blink">▊</span>}
    </div>
  );
}
