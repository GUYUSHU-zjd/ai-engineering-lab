import { useState } from 'react';
import { DocumentManager } from './DocumentManager';

interface SidebarProps { onSend: (text: string) => void; }

const CATEGORIES = [
  { icon: '🌤️', label: '天气查询', open: true, items: [
    { text: '北京天气', query: '北京天气怎么样？' },
    { text: '上海温度', query: '上海今天的温度' },
    { text: '广州湿度', query: '广州湿度大吗？' },
  ]},
  { icon: '🔍', label: '网络搜索', items: [
    { text: '今日热点', query: '今天的热点新闻' },
    { text: 'AI 发展', query: '人工智能最新发展' },
    { text: 'Python 教程', query: 'Python编程教程' },
  ]},
  { icon: '🧮', label: '数学计算', items: [
    { text: '简单计算', query: '计算 125 * 8' },
    { text: '解方程', query: '解方程 x^2 - 5x + 6 = 0' },
    { text: '三角函数', query: '计算 sin(π/4)' },
  ]},
  { icon: '📅', label: '日期时间', items: [
    { text: '今天日期', query: '今天是几号？' },
    { text: '当前时间', query: '现在几点？' },
    { text: '查看日历', query: '查看本月的日历' },
  ]},
  { icon: '📈', label: '销售预测', items: [
    { text: '销售预测', query: '预测产品P001在店铺S001的下周销售额' },
    { text: '促销影响', query: '预测本月促销活动对销售额的影响' },
  ]},
];

export function Sidebar({ onSend }: SidebarProps) {
  const [openCats, setOpenCats] = useState<Set<number>>(new Set([0]));

  const toggle = (i: number) => {
    setOpenCats(prev => {
      const next = new Set(prev);
      next.has(i) ? next.delete(i) : next.add(i);
      return next;
    });
  };

  return (
    <aside className="glass rounded-2xl p-3.5 h-full overflow-y-auto text-sm max-md:hidden">
      <h3 className="text-xs font-semibold text-slate-400 dark:text-slate-500 uppercase tracking-wider mb-3 pl-1">
        💡 快速示例
      </h3>
      {CATEGORIES.map((cat, i) => (
        <div key={cat.label} className="mb-2">
          <button
            onClick={() => toggle(i)}
            className="flex items-center gap-1.5 w-full py-1 text-xs text-slate-500 dark:text-slate-400
                       hover:text-slate-700 dark:hover:text-slate-300 transition-colors"
          >
            <span className={`text-[0.6rem] transition-transform ${openCats.has(i) ? 'rotate-90' : ''}`}>▶</span>
            <span>{cat.icon}</span>
            <span className="font-medium">{cat.label}</span>
          </button>
          {openCats.has(i) && (
            <div className="ml-4 mt-1 space-y-0.5">
              {cat.items.map(item => (
                <button
                  key={item.text}
                  onClick={() => onSend(item.query)}
                  className="block w-full text-left px-2.5 py-1.5 text-xs text-slate-500 dark:text-slate-400
                             hover:text-slate-800 dark:hover:text-slate-200 hover:bg-white/50 dark:hover:bg-white/5
                             rounded-lg transition-all duration-150"
                >
                  {item.text}
                </button>
              ))}
            </div>
          )}
        </div>
      ))}
      <DocumentManager />
    </aside>
  );
}
