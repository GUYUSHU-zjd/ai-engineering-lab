import type { SourceInfo } from "../../types";

interface Props {
  sources: SourceInfo[];
  visible: boolean;
  onClose: () => void;
}

export function Citations({ sources, visible, onClose }: Props) {
  if (!visible || sources.length === 0) return null;

  return (
    <div className="animate-slide-in-right">
      {/* 标题 */}
      <div className="sticky top-0 bg-surface-raised border-b border-border-subtle px-4 py-3 flex items-center justify-between z-10">
        <h3 className="text-xs font-semibold text-text-primary flex items-center gap-2">
          <span className="text-mint">📎</span>
          引用来源
          <span className="text-text-muted font-normal">{sources.length}</span>
        </h3>
        <button
          onClick={onClose}
          className="text-text-muted hover:text-text-primary text-sm transition-colors"
        >
          ✕
        </button>
      </div>

      {/* 来源列表 */}
      <div className="p-3 space-y-3">
        {sources.map((s, i) => (
          <div
            key={i}
            className="bg-surface-card border border-border-subtle rounded-lg p-3.5 hover:border-border-hover transition-colors"
          >
            {/* 编号 + 文件名 */}
            <div className="flex items-center gap-2 mb-2">
              <span className="text-2xs font-mono text-mint bg-mint/10 px-1.5 py-0.5 rounded">
                [{i + 1}]
              </span>
              <span className="text-xs text-text-primary font-medium truncate">
                {s.source.split("/").pop()?.replace(/\.\w+$/, "") || s.source}
              </span>
            </div>

            {/* 内容片段 */}
            <p className="text-xs text-text-secondary leading-relaxed line-clamp-4">
              {s.content_snippet}
            </p>

            {/* 底部来源路径 */}
            <p className="text-2xs text-text-muted mt-2 truncate font-mono">
              {s.source}
            </p>
          </div>
        ))}
      </div>
    </div>
  );
}
