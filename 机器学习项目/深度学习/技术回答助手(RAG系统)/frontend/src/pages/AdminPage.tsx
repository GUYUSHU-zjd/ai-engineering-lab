import { useHealth } from "../api/useHealth";
import { useChatStore } from "../stores/chatStore";

interface Props {
  onBack: () => void;
}

export function AdminPage({ onBack }: Props) {
  const { health, refresh } = useHealth();
  const store = useChatStore();

  const statusBadge = (s: string) => {
    const config: Record<string, string> = {
      healthy: "bg-mint/10 text-mint border-mint/20",
      degraded: "bg-accent-gold/10 text-accent-gold border-accent-gold/20",
      unhealthy: "bg-semantic-error/10 text-semantic-error border-semantic-error/20",
      unknown: "bg-surface-card text-text-muted border-border-subtle",
    };
    return config[s] || config.unknown;
  };

  const statusIcon = (s: string) =>
    s === "healthy" ? "●" : s === "degraded" ? "◐" : "○";

  return (
    <div className="h-full overflow-y-auto">
      <div className="max-w-2xl mx-auto p-6 space-y-6">
        {/* 返回 */}
        <button
          onClick={onBack}
          className="text-xs text-text-muted hover:text-text-secondary transition-colors flex items-center gap-1"
        >
          ← 返回对话
        </button>

        {/* 标题 */}
        <div>
          <h2 className="text-lg font-semibold text-text-primary">系统状态</h2>
          <p className="text-xs text-text-muted mt-1">技术回答助手 v0.2 · Agentic RAG · 混合检索</p>
        </div>

        {/* 健康检查卡片 */}
        <div className="bg-surface-card border border-border-subtle rounded-xl overflow-hidden">
          <div className="flex items-center justify-between px-5 py-4 border-b border-border-subtle">
            <h3 className="text-sm font-medium text-text-primary">组件健康检查</h3>
            <button
              onClick={refresh}
              className="text-xs text-text-muted hover:text-accent-gold transition-colors px-2 py-1 rounded hover:bg-accent-gold/5"
            >
              🔄 刷新
            </button>
          </div>

          <div className="divide-y divide-border-subtle">
            {health?.components ? (
              Object.entries(health.components).map(([name, comp]) => (
                <div key={name} className="flex items-center justify-between px-5 py-3.5">
                  <div className="flex items-center gap-3">
                    <span className={`text-xs ${comp.status === "healthy" ? "text-mint" : comp.status === "degraded" ? "text-accent-gold" : "text-semantic-error"}`}>
                      {statusIcon(comp.status)}
                    </span>
                    <div>
                      <p className="text-sm text-text-primary capitalize">{name}</p>
                      {comp.message && (
                        <p className="text-xs text-text-muted mt-0.5">{comp.message}</p>
                      )}
                    </div>
                  </div>
                  <div className="text-right">
                    <span className={`text-xs px-2 py-0.5 rounded border ${statusBadge(comp.status)}`}>
                      {comp.status}
                    </span>
                    {comp.latency_ms > 0 && (
                      <p className="text-2xs text-text-muted mt-1 font-mono">
                        {comp.latency_ms.toFixed(0)}ms
                      </p>
                    )}
                  </div>
                </div>
              ))
            ) : (
              <div className="px-5 py-8 text-center text-text-muted text-sm">
                加载中…
              </div>
            )}
          </div>
        </div>

        {/* 会话统计 */}
        <div className="bg-surface-card border border-border-subtle rounded-xl p-5">
          <h3 className="text-sm font-medium text-text-primary mb-3">会话统计</h3>
          <div className="grid grid-cols-3 gap-4">
            <div>
              <p className="text-2xl font-semibold text-text-primary font-mono">
                {store.conversations.length}
              </p>
              <p className="text-xs text-text-muted mt-1">活跃会话</p>
            </div>
            <div>
              <p className="text-2xl font-semibold text-text-primary font-mono">
                {store.conversations.reduce((sum, c) => sum + c.messages.length, 0)}
              </p>
              <p className="text-xs text-text-muted mt-1">总消息数</p>
            </div>
            <div>
              <p className="text-2xl font-semibold text-accent-gold font-mono">
                {store.agentic ? "ON" : "OFF"}
              </p>
              <p className="text-xs text-text-muted mt-1">Agentic</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
