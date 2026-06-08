import type { DomainInfo } from "../../types";

interface Props {
  domain: string;
  domains: DomainInfo[];
  onSend: (text: string) => void;
}

const QUESTIONS: Record<string, { q: string; desc: string }[]> = {
  langchain: [
    { q: "如何创建工具调用 Agent？", desc: "Agent + Tools 完整示例" },
    { q: "LCEL 的 | 管道操作符怎么用？", desc: "Runnable 链式组合" },
    { q: "RAG 检索增强生成如何实现？", desc: "文档加载→向量化→检索→生成" },
  ],
  default: [
    { q: "这个框架的核心概念是什么？", desc: "快速了解基础" },
    { q: "如何快速开始第一个项目？", desc: "安装与最小示例" },
    { q: "常见的最佳实践有哪些？", desc: "生产环境建议" },
  ],
};

export function Welcome({ domain, domains, onSend }: Props) {
  const info = domains.find((d) => d.id === domain);
  const items = QUESTIONS[domain] || QUESTIONS.default;

  return (
    <div className="flex items-center justify-center h-full px-4">
      <div className="text-center max-w-md space-y-8">
        {/* Logo 图形 */}
        <div className="flex justify-center">
          <svg width="56" height="56" viewBox="0 0 56 56" fill="none">
            {/* 六边形外框 */}
            <polygon
              points="28,4 50,16 50,40 28,52 6,40 6,16"
              fill="none"
              stroke="#e6b450"
              strokeWidth="1.5"
              opacity="0.4"
            />
            {/* 内部节点 */}
            <circle cx="28" cy="16" r="3" fill="#e6b450" opacity="0.8" />
            <circle cx="17" cy="28" r="2.5" fill="#c9863e" opacity="0.5" />
            <circle cx="39" cy="28" r="2.5" fill="#c9863e" opacity="0.5" />
            <circle cx="22" cy="38" r="2" fill="#7ec8a0" opacity="0.4" />
            <circle cx="34" cy="38" r="2" fill="#7ec8a0" opacity="0.4" />
            {/* 连线 */}
            <line x1="28" y1="19" x2="19.5" y2="26" stroke="#e6b450" strokeWidth="1" opacity="0.3" />
            <line x1="28" y1="19" x2="36.5" y2="26" stroke="#e6b450" strokeWidth="1" opacity="0.3" />
            <line x1="17" y1="30" x2="22" y2="36" stroke="#c9863e" strokeWidth="0.8" opacity="0.2" />
            <line x1="39" y1="30" x2="34" y2="36" stroke="#c9863e" strokeWidth="0.8" opacity="0.2" />
          </svg>
        </div>

        {/* 标题 */}
        <div className="space-y-2">
          <h2 className="text-base font-semibold text-text-primary">
            {info ? `${info.icon} ${info.name}` : "技术回答助手"}
          </h2>
          <p className="text-sm text-text-muted leading-relaxed">
            {info
              ? `${info.description}。输入问题开始检索回答。`
              : "基于 RAG 架构的技术文档智能问答系统"}
          </p>
        </div>

        {/* 引导卡片 */}
        <div className="grid gap-2">
          {items.map((item) => (
            <button
              key={item.q}
              onClick={() => onSend(item.q)}
              className="group w-full text-left bg-surface-card border border-border-subtle
                         hover:border-accent-gold/20 hover:bg-accent-gold/[0.03]
                         rounded-xl px-4 py-3 transition-all duration-200"
            >
              <p className="text-sm text-text-primary group-hover:text-accent-gold transition-colors">
                {item.q}
              </p>
              <p className="text-xs text-text-muted mt-1">{item.desc}</p>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
