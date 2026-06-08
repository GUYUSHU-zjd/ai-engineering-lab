import { useState, useMemo } from "react";

interface Props {
  language?: string;
  code: string;
}

export function CodeBlock({ language, code }: Props) {
  const [copied, setCopied] = useState(false);

  const lines = useMemo(() => code.split("\n"), [code]);
  const showNumbers = lines.length > 8;

  const copy = () => {
    navigator.clipboard.writeText(code);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  return (
    <div className="my-4 rounded-xl overflow-hidden border border-border-subtle bg-code-bg">
      {/* 头部 */}
      <div className="flex items-center justify-between px-4 py-2 bg-surface-card/30 border-b border-border-subtle">
        <span className="text-2xs text-text-muted font-mono tracking-wider uppercase">
          {language || "code"}
        </span>
        <button
          onClick={copy}
          className={`text-2xs font-medium transition-all duration-200 ${
            copied ? "text-mint" : "text-text-muted hover:text-accent-gold"
          }`}
        >
          {copied ? "✓ Copied" : "Copy"}
        </button>
      </div>

      {/* 代码 */}
      <div className="overflow-x-auto">
        <table className="w-full border-collapse">
          <tbody>
            {lines.map((line, i) => (
              <tr
                key={i}
                className="hover:bg-accent-gold/[0.03] transition-colors"
              >
                {showNumbers && (
                  <td className="select-none text-right pr-4 pl-3 py-0.5 text-2xs font-mono text-text-muted/40 w-12 border-r border-border-subtle/30">
                    {i + 1}
                  </td>
                )}
                <td className="px-4 py-0.5">
                  <pre className="text-sm leading-relaxed font-mono text-code-text">
                    <code>{line || " "}</code>
                  </pre>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
