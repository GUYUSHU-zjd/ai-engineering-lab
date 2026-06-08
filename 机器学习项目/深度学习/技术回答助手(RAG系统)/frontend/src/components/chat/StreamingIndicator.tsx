interface Props {
  stage: string;
  message: string;
}

const STAGE_LABELS: Record<string, string> = {
  analyzing: "🔍",
  retrieving: "📚",
  generating: "✍️",
  synthesizing: "🧩",
  verifying: "✅",
};

export function StreamingIndicator({ stage, message }: Props) {
  const emoji = STAGE_LABELS[stage] || "⏳";
  return (
    <div className="flex items-center gap-2 text-xs text-text-secondary py-2 animate-pulse">
      <span>{emoji}</span>
      <span>{message}</span>
    </div>
  );
}
