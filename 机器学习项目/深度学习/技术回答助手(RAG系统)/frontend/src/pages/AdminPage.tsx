import { useHealth } from "../api/useHealth";

interface Props {
  onBack: () => void;
}

export function AdminPage({ onBack }: Props) {
  const { health, refresh } = useHealth();

  const statusColor = (s: string) =>
    s === "healthy" ? "text-green-400" : s === "degraded" ? "text-yellow-400" : "text-red-400";

  const statusIcon = (s: string) =>
    s === "healthy" ? "✅" : s === "degraded" ? "⚠️" : "❌";

  return (
    <div className="h-full overflow-y-auto p-6 max-w-3xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-lg font-bold">⚙️ 系统状态</h2>
        <button
          onClick={onBack}
          className="text-sm text-text-secondary hover:text-text-primary"
        >
          ← 返回对话
        </button>
      </div>

      {/* 健康状态 */}
      <div className="bg-bg-secondary border border-bg-card rounded-xl p-5 mb-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-medium">组件健康检查</h3>
          <button
            onClick={refresh}
            className="text-xs bg-bg-card px-3 py-1 rounded-lg hover:bg-accent-primary transition-colors"
          >
            🔄 刷新
          </button>
        </div>

        {health?.components ? (
          <div className="space-y-3">
            {Object.entries(health.components).map(([name, comp]) => (
              <div
                key={name}
                className="flex items-center justify-between bg-bg-primary rounded-lg px-4 py-3"
              >
                <div className="flex items-center gap-3">
                  <span>{statusIcon(comp.status)}</span>
                  <div>
                    <p className="font-medium text-sm">{name}</p>
                    {comp.message && (
                      <p className="text-xs text-text-secondary">{comp.message}</p>
                    )}
                  </div>
                </div>
                <div className="text-right">
                  <p className={`text-sm font-medium ${statusColor(comp.status)}`}>
                    {comp.status}
                  </p>
                  {comp.latency_ms > 0 && (
                    <p className="text-xs text-text-secondary">
                      {comp.latency_ms.toFixed(0)}ms
                    </p>
                  )}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-text-secondary text-sm">加载中...</p>
        )}
      </div>

      {/* 版本信息 */}
      <div className="bg-bg-secondary border border-bg-card rounded-xl p-5">
        <h3 className="font-medium mb-2">版本信息</h3>
        <p className="text-sm text-text-secondary">技术回答助手 (RAG) v0.2.0</p>
        <p className="text-xs text-text-secondary mt-1">
          基于 NVIDIA RAG Blueprint 架构设计 · Agentic RAG · 混合检索 · 流式输出
        </p>
      </div>
    </div>
  );
}
