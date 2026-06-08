import { useState } from "react";
import type { Conversation } from "../../types";

interface Props {
  conversations: Conversation[];
  activeId: string | null;
  visible: boolean;
  onSelect: (id: string) => void;
  onNew: () => void;
  onDelete: (id: string) => void;
}

export function Sidebar({ conversations, activeId, visible, onSelect, onNew, onDelete }: Props) {
  const [confirmDelete, setConfirmDelete] = useState<string | null>(null);

  if (!visible) return null;

  const handleDelete = (id: string, e: React.MouseEvent) => {
    e.stopPropagation();
    if (confirmDelete === id) {
      onDelete(id);
      setConfirmDelete(null);
    } else {
      setConfirmDelete(id);
      setTimeout(() => setConfirmDelete(null), 3000);
    }
  };

  const formatDate = (ts: number) => {
    const d = new Date(ts);
    const now = new Date();
    if (d.toDateString() === now.toDateString()) {
      return d.toLocaleTimeString("zh-CN", { hour: "2-digit", minute: "2-digit" });
    }
    return d.toLocaleDateString("zh-CN", { month: "short", day: "numeric" });
  };

  return (
    <aside className="w-56 shrink-0 bg-surface-raised border-r border-border-subtle flex flex-col animate-fade-in">
      <div className="p-3">
        <button
          onClick={onNew}
          className="w-full flex items-center justify-center gap-1.5 py-2 text-xs font-medium rounded-lg
                     border border-border-subtle text-text-secondary hover:text-accent-gold
                     hover:border-accent-gold/30 hover:bg-accent-gold/5 transition-all duration-200"
        >
          <svg width="12" height="12" viewBox="0 0 12 12" fill="none">
            <path d="M6 1v10M1 6h10" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />
          </svg>
          新对话
        </button>
      </div>

      <div className="flex-1 overflow-y-auto px-2 pb-2 space-y-0.5">
        {conversations.map((c) => (
          <div
            key={c.id}
            onClick={() => onSelect(c.id)}
            className={`group flex items-center gap-2 px-3 py-2 rounded-md cursor-pointer text-xs transition-all ${
              c.id === activeId
                ? "bg-accent-gold/10 text-accent-gold border border-accent-gold/15"
                : "text-text-secondary border border-transparent hover:bg-surface-card hover:text-text-primary"
            }`}
          >
            {/* 活跃指示点 */}
            <span
              className={`w-1.5 h-1.5 rounded-full shrink-0 ${
                c.id === activeId ? "bg-accent-gold" : "bg-text-muted/30"
              }`}
            />

            <div className="flex-1 min-w-0">
              <p className="truncate">{c.title}</p>
              <p className="text-2xs text-text-muted mt-0.5">{formatDate(c.updatedAt)}</p>
            </div>

            <button
              onClick={(e) => handleDelete(c.id, e)}
              className={`shrink-0 text-xs transition-all ${
                confirmDelete === c.id
                  ? "text-semantic-error font-medium"
                  : "opacity-0 group-hover:opacity-100 text-text-muted hover:text-semantic-error"
              }`}
            >
              {confirmDelete === c.id ? "确认?" : "×"}
            </button>
          </div>
        ))}

        {conversations.length === 0 && (
          <div className="text-center py-8 space-y-2">
            <div className="w-8 h-8 mx-auto rounded-lg bg-surface-card flex items-center justify-center">
              <svg width="14" height="14" viewBox="0 0 14 14" fill="none">
                <path d="M7 1v12M1 7h12" stroke="#6b655c" strokeWidth="1.5" strokeLinecap="round" />
              </svg>
            </div>
            <p className="text-xs text-text-muted">暂无对话</p>
          </div>
        )}
      </div>

      <div className="p-3 border-t border-border-subtle">
        <p className="text-2xs text-text-muted text-center font-mono">
          {conversations.length} 个会话
        </p>
      </div>
    </aside>
  );
}
