interface Props {
  stage: string;
  message: string;
}

const STAGE_ICONS: Record<string, string> = {
  analyzing: "🔍",
  retrieving: "📚",
  generating: "✍️",
  synthesizing: "🧩",
  verifying: "✅",
};

export function StreamingIndicator({ stage, message }: Props) {
  return (
    <div className="flex items-center gap-2 py-2 px-1">
      <span className="text-xs">{STAGE_ICONS[stage] || "⏳"}</span>
      <span className="text-xs text-text-muted">{message}</span>
      <span className="flex gap-0.5 ml-1">
        <span className="w-1 h-1 bg-accent-gold/40 rounded-full animate-pulse-dot" />
        <span className="w-1 h-1 bg-accent-gold/40 rounded-full animate-pulse-dot" style={{ animationDelay: "0.2s" }} />
        <span className="w-1 h-1 bg-accent-gold/40 rounded-full animate-pulse-dot" style={{ animationDelay: "0.4s" }} />
      </span>
    </div>
  );
}
