interface Props {
  enabled: boolean;
  onChange: (v: boolean) => void;
}

export function AgenticToggle({ enabled, onChange }: Props) {
  return (
    <button
      onClick={() => onChange(!enabled)}
      className={`flex items-center gap-1.5 px-2.5 py-1 rounded-md text-2xs font-medium transition-all duration-200 ${
        enabled
          ? "bg-accent-gold/10 text-accent-gold border border-accent-gold/20"
          : "text-text-muted border border-transparent hover:border-border-subtle hover:text-text-secondary"
      }`}
      title="Agentic RAG：复杂问题自动拆解为子任务"
    >
      <span className={`text-xs ${enabled ? "animate-pulse" : ""}`}>
        {enabled ? "⚡" : "○"}
      </span>
      Agentic
    </button>
  );
}
