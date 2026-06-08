import type { Conversation } from "../../types";

interface Props {
  conversations: Conversation[];
  activeId: string | null;
  onSelect: (id: string) => void;
  onNew: () => void;
  onDelete: (id: string) => void;
}

export function Sidebar({ conversations, activeId, onSelect, onNew, onDelete }: Props) {
  return (
    <aside className="w-60 shrink-0 bg-bg-secondary border-r border-bg-card flex flex-col">
      {/* 新对话按钮 */}
      <div className="p-3">
        <button
          onClick={onNew}
          className="w-full py-2 text-sm bg-accent-primary hover:bg-accent-hover text-white rounded-lg transition-colors"
        >
          + 新对话
        </button>
      </div>

      {/* 会话列表 */}
      <div className="flex-1 overflow-y-auto px-2 pb-2 space-y-1">
        {conversations.map((c) => (
          <div
            key={c.id}
            onClick={() => onSelect(c.id)}
            className={`group flex items-center gap-2 px-3 py-2 rounded-lg cursor-pointer text-sm transition-colors ${
              c.id === activeId
                ? "bg-accent-primary/20 text-accent-light"
                : "text-text-secondary hover:bg-bg-card/50 hover:text-text-primary"
            }`}
          >
            <span className="truncate flex-1">{c.title}</span>
            <button
              onClick={(e) => {
                e.stopPropagation();
                onDelete(c.id);
              }}
              className="opacity-0 group-hover:opacity-100 text-text-secondary hover:text-red-400 text-xs transition-all"
            >
              🗑
            </button>
          </div>
        ))}
        {conversations.length === 0 && (
          <p className="text-xs text-text-secondary text-center py-8">暂无对话</p>
        )}
      </div>

      {/* 底部信息 */}
      <div className="p-3 border-t border-bg-card">
        <p className="text-xs text-text-secondary text-center">
          {conversations.length} 个会话
        </p>
      </div>
    </aside>
  );
}
