import { AgenticToggle } from "../chat/AgenticToggle";
import type { DomainInfo } from "../../types";

interface Props {
  domains: DomainInfo[];
  activeDomain: string;
  agentic: boolean;
  onDomainChange: (id: string) => void;
  onAgenticChange: (v: boolean) => void;
  onAdminClick: () => void;
  onToggleSidebar: () => void;
}

export function Header({
  domains, activeDomain, agentic,
  onDomainChange, onAgenticChange, onAdminClick, onToggleSidebar,
}: Props) {
  return (
    <header className="h-11 shrink-0 bg-surface-raised border-b border-border-subtle flex items-center justify-between px-4 z-20">
      <div className="flex items-center gap-3">
        <button
          onClick={onToggleSidebar}
          className="text-text-muted hover:text-text-secondary transition-colors text-sm"
        >
          ☰
        </button>

        <span className="text-xs font-semibold text-text-primary tracking-wide">
          技术回答助手
        </span>

        <div className="h-4 w-px bg-border-subtle" />

        <select
          value={activeDomain}
          onChange={(e) => onDomainChange(e.target.value)}
          className="bg-transparent text-text-secondary text-xs cursor-pointer outline-none hover:text-text-primary transition-colors"
        >
          {domains.map((d) => (
            <option key={d.id} value={d.id} className="bg-surface-card text-text-primary">
              {d.icon} {d.name}
            </option>
          ))}
        </select>
      </div>

      <div className="flex items-center gap-2">
        <AgenticToggle enabled={agentic} onChange={onAgenticChange} />
        <button
          onClick={onAdminClick}
          className="text-text-muted hover:text-text-secondary text-xs transition-colors px-2 py-1 rounded-md hover:bg-surface-card"
        >
          ⚙
        </button>
      </div>
    </header>
  );
}
