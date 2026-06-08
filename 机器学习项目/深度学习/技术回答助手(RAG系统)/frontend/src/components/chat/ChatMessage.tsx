import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { CodeBlock } from "../ui/CodeBlock";
import type { Message } from "../../types";

interface Props {
  message: Message;
}

export function ChatMessage({ message }: Props) {
  const isUser = message.role === "user";

  return (
    <div className={`flex gap-3 ${isUser ? "justify-end" : "justify-start"}`}>
      {/* 头像 */}
      <div
        className={`w-8 h-8 rounded-lg flex items-center justify-center text-sm shrink-0 ${
          isUser ? "order-2 bg-accent-primary" : "order-1 bg-bg-card"
        }`}
      >
        {isUser ? "🧑" : "🤖"}
      </div>

      {/* 内容 */}
      <div
        className={`max-w-[80%] min-w-0 ${
          isUser
            ? "order-1 bg-accent-primary text-white px-4 py-2.5 rounded-2xl rounded-tr-sm"
            : "order-2 bg-bg-secondary border border-bg-card px-5 py-3 rounded-2xl rounded-tl-sm"
        }`}
      >
        {isUser ? (
          <p className="whitespace-pre-wrap text-sm">{message.content}</p>
        ) : (
          <div className="prose prose-sm prose-invert max-w-none">
            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              components={{
                code({ className, children, ...props }) {
                  const match = /language-(\w+)/.exec(className || "");
                  const code = String(children).replace(/\n$/, "");
                  // 围栏代码块
                  if (match || code.includes("\n")) {
                    return (
                      <CodeBlock
                        language={match?.[1]}
                        code={code}
                      />
                    );
                  }
                  // 行内代码
                  return (
                    <code
                      className="bg-bg-card/50 px-1.5 py-0.5 rounded text-accent-light text-sm"
                      {...props}
                    >
                      {children}
                    </code>
                  );
                },
                // 表格样式
                table({ children }) {
                  return (
                    <div className="overflow-x-auto my-3">
                      <table className="min-w-full border-collapse border border-bg-card text-sm">
                        {children}
                      </table>
                    </div>
                  );
                },
                th({ children }) {
                  return (
                    <th className="border border-bg-card bg-bg-card/30 px-3 py-2 text-left font-medium">
                      {children}
                    </th>
                  );
                },
                td({ children }) {
                  return (
                    <td className="border border-bg-card px-3 py-2">
                      {children}
                    </td>
                  );
                },
              }}
            >
              {message.content}
            </ReactMarkdown>
          </div>
        )}

        {/* 引用来源 */}
        {message.sources && message.sources.length > 0 && (
          <div className="mt-3 pt-3 border-t border-bg-card/50">
            <p className="text-xs text-text-secondary mb-2">
              📎 引用来源 ({message.sources.length})
            </p>
            <div className="flex flex-wrap gap-1.5">
              {message.sources.map((s, i) => (
                <span
                  key={i}
                  className="text-xs bg-bg-card/50 px-2 py-0.5 rounded text-text-secondary"
                  title={s.content_snippet}
                >
                  {s.source.split("/").pop()?.replace(/\.md$/, "") || s.source}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Agentic 标记 */}
        {message.fromAgentic && (
          <div className="mt-2 text-xs text-accent-light">⚡ Agentic 处理</div>
        )}
      </div>
    </div>
  );
}
