import ReactMarkdown from "react-markdown";

interface Props {
  content: string;
}

export function ReportView({ content }: Props) {
  if (!content) return null;

  return (
    <div className="report-view">
      <ReactMarkdown>{content}</ReactMarkdown>
    </div>
  );
}
