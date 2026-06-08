interface Step {
  label: string;
  status: "pending" | "running" | "done" | "error";
}

interface Props {
  visible: boolean;
  steps: Step[];
  summary?: string;
}

export function ReasoningPanel({ visible, steps, summary }: Props) {
  if (!visible) return null;

  return (
    <div className="border-t border-border-subtle p-4 space-y-3">
      <h4 className="text-2xs font-semibold text-text-muted uppercase tracking-wider">
        ⚡ Agentic 推理过程
      </h4>

      {/* 步骤列表 */}
      <div className="space-y-1.5">
        {steps.map((step, i) => (
          <div key={i} className="flex items-center gap-2 text-xs">
            <span className={`text-xs ${
              step.status === "running" ? "animate-pulse" : ""
            }`}>
              {step.status === "done" ? "✅" :
               step.status === "running" ? "⏳" :
               step.status === "error" ? "❌" : "○"}
            </span>
            <span className={
              step.status === "running" ? "text-accent-gold" :
              step.status === "done" ? "text-text-secondary" :
              "text-text-muted"
            }>
              {step.label}
            </span>
          </div>
        ))}
      </div>

      {/* 摘要 */}
      {summary && (
        <p className="text-xs text-text-muted leading-relaxed pt-2 border-t border-border-subtle">
          {summary}
        </p>
      )}
    </div>
  );
}
