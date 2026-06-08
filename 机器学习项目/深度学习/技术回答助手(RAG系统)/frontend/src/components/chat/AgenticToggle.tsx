interface Props {
  enabled: boolean;
  onChange: (v: boolean) => void;
}

export function AgenticToggle({ enabled, onChange }: Props) {
  return (
    <button
      onClick={() => onChange(!enabled)}
      className={`flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
        enabled
          ? "bg-accent-light/20 text-accent-light border border-accent-light/30"
          : "bg-bg-card/30 text-text-secondary border border-transparent hover:border-bg-card"
      }`}
      title="Agentic RAG：复杂问题自动拆解为子任务"
    >
      <span>{enabled ? "⚡" : "○"}</span>
      <span>Agentic</span>
    </button>
  );
}
