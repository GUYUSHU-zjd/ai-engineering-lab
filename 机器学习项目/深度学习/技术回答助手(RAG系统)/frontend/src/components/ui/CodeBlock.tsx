import { useState } from "react";

interface Props {
  language?: string;
  code: string;
}

export function CodeBlock({ language, code }: Props) {
  const [copied, setCopied] = useState(false);

  const copy = () => {
    navigator.clipboard.writeText(code);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="my-3 rounded-lg overflow-hidden border border-bg-card bg-black/30">
      <div className="flex items-center justify-between px-4 py-1.5 bg-bg-card/50 text-xs text-text-secondary">
        <span>{language || "code"}</span>
        <button
          onClick={copy}
          className="hover:text-text-primary transition-colors"
        >
          {copied ? "✓ 已复制" : "📋 复制"}
        </button>
      </div>
      <pre className="p-4 overflow-x-auto text-sm leading-relaxed">
        <code className={`language-${language || ""}`}>{code}</code>
      </pre>
    </div>
  );
}
