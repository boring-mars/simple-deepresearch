import { useState, FormEvent } from "react";

interface Props {
  onSubmit: (query: string) => void;
  disabled: boolean;
}

export function SearchInput({ onSubmit, disabled }: Props) {
  const [query, setQuery] = useState("");

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    const trimmed = query.trim();
    if (trimmed) {
      onSubmit(trimmed);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="search-input">
      <input
        type="text"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder="输入你想研究的问题..."
        disabled={disabled}
      />
      <button type="submit" disabled={disabled || !query.trim()}>
        研究
      </button>
    </form>
  );
}
