import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Avatar } from "../ui/Avatar";
import { CodeBlock } from "../ui/CodeBlock";
import type { Message } from "../../types";

interface Props {
  message: Message;
  onSourceClick?: (sources: Message["sources"]) => void;
}

function formatTime(ts: number): string {
  return new Date(ts).toLocaleTimeString("zh-CN", { hour: "2-digit", minute: "2-digit" });
}

export function ChatMessage({ message, onSourceClick }: Props) {
  const isUser = message.role === "user";
  const [copied, setCopied] = useState(false);
  const [sourcesExpanded, setSourcesExpanded] = useState(false);

  const copyMessage = () => {
    navigator.clipboard.writeText(message.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  const sources = message.sources || [];
  const visibleSources = sourcesExpanded ? sources : sources.slice(0, 3);
  const hiddenCount = sources.length - 3;

  return (
    <div className={`flex gap-3 animate-fade-in group ${isUser ? "flex-row-reverse" : ""}`}>
      {/* 头像 */}
      <Avatar role={message.role} />

      {/* 内容区 */}
      <div className={`min-w-0 ${isUser ? "max-w-[70%]" : "max-w-[85%]"}`}>
        {/* 时间戳 */}
        <div className={`flex items-center gap-2 mb-1 ${isUser ? "justify-end" : ""}`}>
          <span className="text-2xs text-text-muted">{formatTime(message.timestamp)}</span>
        </div>

        {isUser ? (
          /* 用户消息 */
          <div className="bg-surface-card border border-border-subtle px-4 py-2.5 rounded-2xl rounded-tr-md">
            <p className="text-sm text-text-primary whitespace-pre-wrap">{message.content}</p>
          </div>
        ) : (
          /* AI 消息 */
          <div className="space-y-3">
            {/* 内容 */}
            <div className="prose prose-sm">
              <ReactMarkdown
                remarkPlugins={[remarkGfm]}
                components={{
                  code({ className, children, ...props }) {
                    const match = /language-(\w+)/.exec(className || "");
                    const code = String(children).replace(/\n$/, "");
                    if (match || code.includes("\n")) {
                      return <CodeBlock language={match?.[1]} code={code} />;
                    }
                    return (
                      <code className="bg-accent-gold/10 text-accent-gold px-1.5 py-0.5 rounded text-sm font-mono" {...props}>
                        {children}
                      </code>
                    );
                  },
                  table({ children }) {
                    return (
                      <div className="overflow-x-auto my-3">
                        <table className="min-w-full border-collapse border border-border-subtle text-sm">
                          {children}
                        </table>
                      </div>
                    );
                  },
                  th({ children }) {
                    return (
                      <th className="border border-border-subtle bg-accent-gold/5 px-3 py-2 text-left font-medium text-text-secondary">
                        {children}
                      </th>
                    );
                  },
                  td({ children }) {
                    return (
                      <td className="border border-border-subtle px-3 py-2">{children}</td>
                    );
                  },
                }}
              >
                {message.content}
              </ReactMarkdown>
            </div>

            {/* 底部信息栏 */}
            <div className="flex items-center gap-3 flex-wrap">
              {/* 来源引用 */}
              {sources.length > 0 && (
                <div className="flex flex-wrap items-center gap-1.5">
                  {visibleSources.map((s, i) => (
                    <button
                      key={i}
                      onClick={() => onSourceClick?.(sources)}
                      className="text-2xs bg-mint/8 text-mint border border-mint/15 px-2 py-0.5 rounded-md hover:bg-mint/15 transition-colors"
                    >
                      {s.source.split("/").pop()?.replace(/\.\w+$/, "") || s.source}
                    </button>
                  ))}
                  {hiddenCount > 0 && (
                    <button
                      onClick={() => setSourcesExpanded(!sourcesExpanded)}
                      className="text-2xs text-text-muted hover:text-text-secondary transition-colors"
                    >
                      {sourcesExpanded ? "收起" : `+${hiddenCount} 更多`}
                    </button>
                  )}
                </div>
              )}

              {/* Agentic 标签 */}
              {message.fromAgentic && (
                <span className="text-2xs text-accent-gold/70 border border-accent-gold/15 px-2 py-0.5 rounded-md">
                  ⚡ Agentic
                </span>
              )}
            </div>

            {/* 消息操作 */}
            <div className="opacity-0 group-hover:opacity-100 transition-opacity flex items-center gap-1">
              <button
                onClick={copyMessage}
                className={`text-2xs px-2 py-0.5 rounded transition-colors ${
                  copied
                    ? "text-mint bg-mint/5"
                    : "text-text-muted hover:text-text-secondary hover:bg-surface-card"
                }`}
              >
                {copied ? "✓ 已复制" : "复制"}
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
