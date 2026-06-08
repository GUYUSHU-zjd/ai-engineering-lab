import { AgenticToggle } from "../chat/AgenticToggle";
import type { DomainInfo } from "../../types";

interface Props {
  domains: DomainInfo[];
  activeDomain: string;
  agentic: boolean;
  onDomainChange: (id: string) => void;
  onAgenticChange: (v: boolean) => void;
  onAdminClick: () => void;
}

export function Header({
  domains,
  activeDomain,
  agentic,
  onDomainChange,
  onAgenticChange,
  onAdminClick,
}: Props) {
  return (
    <header className="h-14 shrink-0 bg-bg-secondary border-b border-bg-card flex items-center justify-between px-5 z-10">
      <div className="flex items-center gap-4">
        <h1 className="font-bold text-sm">🤖 技术回答助手</h1>
        <select
          value={activeDomain}
          onChange={(e) => onDomainChange(e.target.value)}
          className="bg-bg-primary border border-bg-card text-text-primary text-xs rounded-lg px-3 py-1.5 outline-none focus:border-accent-primary"
        >
          {domains.map((d) => (
            <option key={d.id} value={d.id}>
              {d.icon} {d.name}
            </option>
          ))}
        </select>
      </div>

      <div className="flex items-center gap-3">
        <AgenticToggle enabled={agentic} onChange={onAgenticChange} />
        <button
          onClick={onAdminClick}
          className="text-xs text-text-secondary hover:text-text-primary transition-colors"
        >
          ⚙️ 系统
        </button>
      </div>
    </header>
  );
}
