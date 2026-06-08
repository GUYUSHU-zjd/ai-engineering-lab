import { NavLink } from 'react-router-dom';

export function Header() {
  const linkClass = ({ isActive }: { isActive: boolean }) =>
    `px-3 py-1.5 rounded-lg text-sm font-medium transition-all duration-200 ${
      isActive
        ? 'gradient-brand text-white shadow-md shadow-primary-500/20'
        : 'text-slate-500 dark:text-slate-400 hover:text-slate-800 dark:hover:text-slate-200 hover:bg-white/40 dark:hover:bg-white/5'
    }`;

  return (
    <header className="sticky top-0 z-50 glass-strong border-b border-white/50 dark:border-white/5 mb-4">
      <div className="max-w-[1000px] mx-auto px-4 flex items-center justify-between h-12">
        <NavLink to="/" className="text-lg font-bold gradient-text">
          AI 智能助手
        </NavLink>
        <nav className="flex gap-1">
          <NavLink to="/" end className={linkClass}>智能对话</NavLink>
          <NavLink to="/models" className={linkClass}>模型可视化</NavLink>
          <NavLink to="/settings" className={linkClass}>个性设置</NavLink>
        </nav>
      </div>
    </header>
  );
}
