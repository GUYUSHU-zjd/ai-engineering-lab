import type { SourceInfo } from "../../types";

interface Props {
  sources: SourceInfo[];
  visible: boolean;
  onClose: () => void;
}

export function Citations({ sources, visible, onClose }: Props) {
  if (!visible) return null;

  return (
    <div className="fixed right-0 top-0 h-full w-96 bg-bg-secondary border-l border-bg-card shadow-xl z-50 overflow-y-auto">
      <div className="sticky top-0 bg-bg-secondary border-b border-bg-card px-5 py-4 flex items-center justify-between">
        <h3 className="font-medium">📎 引用来源 ({sources.length})</h3>
        <button
          onClick={onClose}
          className="text-text-secondary hover:text-text-primary text-lg"
        >
          ✕
        </button>
      </div>
      <div className="p-4 space-y-4">
        {sources.map((s, i) => (
          <div
            key={i}
            className="bg-bg-primary border border-bg-card rounded-lg p-4"
          >
            <p className="text-xs text-accent-light font-medium mb-2">
              [{i + 1}] {s.source.split("/").pop() || s.source}
            </p>
            <p className="text-sm text-text-secondary leading-relaxed">
              {s.content_snippet}
            </p>
          </div>
        ))}
      </div>
    </div>
  );
}
