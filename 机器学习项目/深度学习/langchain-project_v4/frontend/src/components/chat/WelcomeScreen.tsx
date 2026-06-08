interface Props { onSend: (text: string) => void; }

const CAPABILITIES = [
  { icon: '🌤️', label: '天气查询', query: '北京今天天气怎么样？' },
  { icon: '🔍', label: '网络搜索', query: '搜索人工智能最新发展' },
  { icon: '🧮', label: '数学计算', query: '解方程 x^2 - 5x + 6 = 0' },
  { icon: '⏰', label: '时间查询', query: '现在几点了？' },
  { icon: '📈', label: '销售预测', query: '预测本月促销活动对销售额的影响' },
  { icon: '✍️', label: '图像识别', query: '帮我识别手写数字' },
];

export function WelcomeScreen({ onSend }: Props) {
  return (
    <div className="flex-1 flex items-center justify-center py-8">
      <div className="text-center max-w-md">
        <div className="text-5xl mb-4 animate-float">✨</div>
        <h2 className="text-xl font-bold gradient-text mb-2">您好，我能为您做什么？</h2>
        <p className="text-sm text-slate-500 dark:text-slate-400 mb-6">
          基于 LangGraph Agent + 智谱AI GLM，支持工具调用和多轮对话
        </p>
        <div className="grid grid-cols-3 gap-2.5">
          {CAPABILITIES.map(c => (
            <button
              key={c.label}
              onClick={() => onSend(c.query)}
              className="glass rounded-xl p-3 text-center hover:-translate-y-0.5
                         hover:shadow-md hover:shadow-primary-500/5 hover:border-primary-500/30
                         active:scale-[0.98] transition-all duration-200 group"
            >
              <span className="text-2xl block mb-1">{c.icon}</span>
              <span className="text-[11px] text-slate-500 dark:text-slate-400 font-medium group-hover:text-slate-700 dark:group-hover:text-slate-300">
                {c.label}
              </span>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
