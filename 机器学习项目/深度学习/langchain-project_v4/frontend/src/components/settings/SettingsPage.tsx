import { useState, useEffect } from 'react';
import { useSettingsStore } from '@/stores/settingsStore';
import { storage } from '@/lib/storage';
import { healthCheck } from '@/lib/api';
import type { SettingsSection, AppSettings } from '@/types';

const SECTIONS: { id: SettingsSection; label: string; icon: string }[] = [
  { id: 'appearance', label: '外观设置', icon: '🎨' },
  { id: 'chat', label: '聊天设置', icon: '💬' },
  { id: 'privacy', label: '隐私设置', icon: '🔒' },
  { id: 'api', label: 'API配置', icon: '🔗' },
  { id: 'about', label: '关于', icon: 'ℹ️' },
];

export function SettingsPage() {
  const [section, setSection] = useState<SettingsSection>('appearance');
  const { settings, update, reset } = useSettingsStore();
  const [serviceStatus, setServiceStatus] = useState('检查中...');
  const [netStatus, setNetStatus] = useState('检查中...');
  const [toast, setToast] = useState('');

  useEffect(() => {
    healthCheck().then(d => {
      setServiceStatus(d.status === 'ok' ? '✅ 正常' : '⚠️ 异常');
      setNetStatus('✅ 已连接');
    }).catch(() => {
      setServiceStatus('❌ 离线');
      setNetStatus('❌ 无法连接');
    });
  }, []);

  const showToast = (msg: string) => { setToast(msg); setTimeout(() => setToast(''), 2000); };

  const fontSizeLabel = (v: number) => {
    const labels: Record<number, string> = {10:'很小',12:'小',14:'稍小',16:'中等',18:'稍大',20:'大',22:'很大',24:'极大'};
    return labels[Math.round(v)] || '自定义';
  };

  const exportData = () => {
    const data = { settings, chatHistory: storage.get('chat_history', []), timestamp: new Date().toISOString() };
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob);
    a.download = `ai-assistant-export-${new Date().toISOString().slice(0,10)}.json`;
    a.click(); URL.revokeObjectURL(a.href);
    showToast('数据已导出');
  };

  const clearData = () => {
    storage.clear();
    reset();
    showToast('所有数据已清除');
  };

  return (
    <div className="grid grid-cols-[200px_1fr] gap-4 min-h-[500px] max-md:grid-cols-1">
      {/* Sidebar */}
      <aside className="glass rounded-2xl p-3.5 h-fit sticky top-16 max-md:static max-md:flex max-md:flex-row max-md:gap-2 max-md:overflow-x-auto">
        {SECTIONS.map(s => (
          <button key={s.id}
            onClick={() => setSection(s.id)}
            className={`flex items-center gap-2.5 w-full px-3 py-2.5 rounded-xl text-sm font-medium transition-all duration-200 max-md:w-auto max-md:shrink-0
              ${section === s.id ? 'gradient-brand text-white shadow-md' : 'text-slate-500 dark:text-slate-400 hover:bg-white/40 dark:hover:bg-white/5'}`}
          >
            <span>{s.icon}</span><span>{s.label}</span>
          </button>
        ))}
      </aside>

      {/* Content */}
      <div className="glass rounded-2xl p-6 animate-fade-in">
        {section === 'appearance' && (
          <div>
            <h2 className="text-lg font-bold mb-5 pb-2 border-b border-slate-200/60 dark:border-white/5">🎨 外观设置</h2>
            <div className="grid grid-cols-2 gap-4 max-md:grid-cols-1">
              {/* Theme */}
              <div className="glass rounded-xl p-4 space-y-2">
                <label className="text-sm font-semibold">界面主题</label>
                <select value={settings.theme} onChange={e => update({ theme: e.target.value as AppSettings['theme'] })}
                  className="w-full rounded-lg border border-slate-200 dark:border-white/10 bg-white/60 dark:bg-slate-900/50 px-3 py-2 text-sm">
                  <option value="light">明亮主题</option>
                  <option value="dark">暗黑主题</option>
                  <option value="auto">自动切换</option>
                </select>
              </div>
              {/* Primary Color */}
              <div className="glass rounded-xl p-4 space-y-2">
                <label className="text-sm font-semibold">主题颜色</label>
                <input type="color" value={settings.primaryColor}
                  onChange={e => update({ primaryColor: e.target.value })}
                  className="w-full h-10 rounded-lg cursor-pointer" />
              </div>
              {/* Background */}
              <div className="glass rounded-xl p-4 space-y-2">
                <label className="text-sm font-semibold">背景样式</label>
                <select value={settings.background}
                  onChange={e => update({ background: e.target.value as AppSettings['background'] })}
                  className="w-full rounded-lg border border-slate-200 dark:border-white/10 bg-white/60 dark:bg-slate-900/50 px-3 py-2 text-sm">
                  <option value="default">默认</option>
                  <option value="gradient">渐变</option>
                  <option value="minimal">极简</option>
                </select>
              </div>
              {/* Font Size */}
              <div className="glass rounded-xl p-4 space-y-2">
                <label className="text-sm font-semibold">字体大小</label>
                <div className="flex items-center gap-3">
                  <input type="range" min="10" max="24" step="0.5" value={settings.fontSize}
                    onChange={e => update({ fontSize: parseFloat(e.target.value) })}
                    className="flex-1 accent-primary-500" />
                  <span className="text-sm font-medium w-24 text-right">{settings.fontSize}px ({fontSizeLabel(settings.fontSize)})</span>
                </div>
              </div>
              {/* Component Opacity */}
              <div className="glass rounded-xl p-4 space-y-2 col-span-2">
                <label className="text-sm font-semibold">组件透明度</label>
                <div className="flex items-center gap-3">
                  <input type="range" min="50" max="100" step="1" value={settings.componentOpacity}
                    onChange={e => update({ componentOpacity: parseInt(e.target.value) })}
                    className="flex-1 accent-primary-500" />
                  <span className="text-sm font-medium w-12 text-right">{settings.componentOpacity}%</span>
                </div>
              </div>
            </div>
          </div>
        )}

        {section === 'chat' && (
          <div>
            <h2 className="text-lg font-bold mb-5 pb-2 border-b border-slate-200/60 dark:border-white/5">💬 聊天设置</h2>
            <div className="grid grid-cols-2 gap-4 max-md:grid-cols-1">
              <div className="glass rounded-xl p-4 space-y-2">
                <label className="text-sm font-semibold">回车键行为</label>
                <select value={settings.enterBehavior}
                  onChange={e => update({ enterBehavior: e.target.value as AppSettings['enterBehavior'] })}
                  className="w-full rounded-lg border border-slate-200 dark:border-white/10 bg-white/60 dark:bg-slate-900/50 px-3 py-2 text-sm">
                  <option value="send">发送消息</option>
                  <option value="newline">换行</option>
                </select>
              </div>
              <div className="glass rounded-xl p-4 space-y-2">
                <label className="text-sm font-semibold">历史消息限制</label>
                <input type="number" min="10" max="200" value={settings.historyLimit}
                  onChange={e => update({ historyLimit: parseInt(e.target.value) || 50 })}
                  className="w-full rounded-lg border border-slate-200 dark:border-white/10 bg-white/60 dark:bg-slate-900/50 px-3 py-2 text-sm" />
              </div>
              <div className="glass rounded-xl p-4 space-y-2 flex items-center justify-between">
                <label className="text-sm font-semibold">自动滚动</label>
                <label className="relative inline-flex items-center cursor-pointer">
                  <input type="checkbox" checked={settings.autoScroll}
                    onChange={e => update({ autoScroll: e.target.checked })} className="sr-only peer" />
                  <div className="w-9 h-5 bg-slate-300 dark:bg-slate-600 rounded-full peer-checked:bg-primary-500
                                after:content-[''] after:absolute after:top-0.5 after:start-[2px] after:bg-white after:rounded-full
                                after:h-4 after:w-4 after:transition-all peer-checked:after:translate-x-full" />
                </label>
              </div>
            </div>
          </div>
        )}

        {section === 'privacy' && (
          <div>
            <h2 className="text-lg font-bold mb-5 pb-2 border-b border-slate-200/60 dark:border-white/5">🔒 隐私设置</h2>
            <div className="grid grid-cols-2 gap-4 max-md:grid-cols-1">
              <div className="glass rounded-xl p-4 space-y-2 flex items-center justify-between">
                <div><label className="text-sm font-semibold block">保存聊天历史</label>
                  <p className="text-xs text-slate-400">在本地保存聊天记录</p></div>
                <label className="relative inline-flex items-center cursor-pointer">
                  <input type="checkbox" checked={settings.saveHistory}
                    onChange={e => update({ saveHistory: e.target.checked })} className="sr-only peer" />
                  <div className="w-9 h-5 bg-slate-300 dark:bg-slate-600 rounded-full peer-checked:bg-primary-500
                                after:content-[''] after:absolute after:top-0.5 after:start-[2px] after:bg-white after:rounded-full
                                after:h-4 after:w-4 after:transition-all peer-checked:after:translate-x-full" />
                </label>
              </div>
              <div className="glass rounded-xl p-4 space-y-2 flex items-center justify-between">
                <div><label className="text-sm font-semibold block">数据收集</label>
                  <p className="text-xs text-slate-400">当前版本未启用</p></div>
                <label className="relative inline-flex items-center cursor-pointer">
                  <input type="checkbox" checked={settings.dataCollection}
                    onChange={e => update({ dataCollection: e.target.checked })} className="sr-only peer" />
                  <div className="w-9 h-5 bg-slate-300 dark:bg-slate-600 rounded-full peer-checked:bg-primary-500
                                after:content-[''] after:absolute after:top-0.5 after:start-[2px] after:bg-white after:rounded-full
                                after:h-4 after:w-4 after:transition-all peer-checked:after:translate-x-full" />
                </label>
              </div>
              <div className="glass rounded-xl p-4 space-y-3 col-span-2">
                <label className="text-sm font-semibold">数据管理</label>
                <div className="flex gap-3">
                  <button onClick={clearData}
                    className="px-4 py-2 rounded-xl bg-red-500 text-white text-sm font-medium hover:bg-red-600 transition-colors">
                    🗑️ 清除所有数据
                  </button>
                  <button onClick={exportData}
                    className="glass px-4 py-2 rounded-xl text-sm font-medium hover:bg-white/80 dark:hover:bg-white/10 transition-colors">
                    📥 导出数据
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}

        {section === 'api' && (
          <div>
            <h2 className="text-lg font-bold mb-5 pb-2 border-b border-slate-200/60 dark:border-white/5">🔗 API配置</h2>
            <div className="grid grid-cols-2 gap-4 max-md:grid-cols-1">
              <div className="glass rounded-xl p-4 space-y-2">
                <label className="text-sm font-semibold">API密钥</label>
                <input type="password" value={settings.apiKey} placeholder="输入您的API密钥"
                  onChange={e => update({ apiKey: e.target.value })}
                  className="w-full rounded-lg border border-slate-200 dark:border-white/10 bg-white/60 dark:bg-slate-900/50 px-3 py-2 text-sm" />
                <p className="text-xs text-slate-400">客户端请求时将附带此密钥</p>
              </div>
              <div className="glass rounded-xl p-4 space-y-2">
                <label className="text-sm font-semibold">服务状态</label>
                <div className="text-sm space-y-1">
                  <div>AI服务: <span className="font-medium">{serviceStatus}</span></div>
                  <div>网络: <span className="font-medium">{netStatus}</span></div>
                </div>
              </div>
            </div>
          </div>
        )}

        {section === 'about' && (
          <div>
            <h2 className="text-lg font-bold mb-5 pb-2 border-b border-slate-200/60 dark:border-white/5">ℹ️ 关于</h2>
            <div className="grid grid-cols-2 gap-4 max-md:grid-cols-1">
              <div className="glass rounded-xl p-4 space-y-1">
                <h3 className="font-bold">AI 智能助手 v2.0</h3>
                <p className="text-sm text-slate-500 dark:text-slate-400">基于 LangChain + LangGraph 构建</p>
                <p className="text-sm text-slate-500 dark:text-slate-400">React + FastAPI + SSE 流式响应</p>
                <p className="text-xs text-slate-400 mt-2">本地存储: <strong>{storage.size()}</strong></p>
              </div>
              <div className="glass rounded-xl p-4 space-y-1">
                <h3 className="font-bold">技术栈</h3>
                <ul className="text-sm text-slate-500 dark:text-slate-400 list-disc list-inside">
                  <li>FastAPI + LangChain + LangGraph</li>
                  <li>React 18 + TypeScript + Tailwind</li>
                  <li>Zustand + React Router</li>
                  <li>KaTeX + react-markdown</li>
                </ul>
              </div>
              <div className="glass rounded-xl p-4 col-span-2">
                <h3 className="font-bold mb-2">功能特性</h3>
                <div className="grid grid-cols-3 gap-2 text-sm">
                  {['🌤️ 天气查询','🔍 网络搜索','🧮 数学计算','⏰ 时间查询','✍️ 手写识别','📈 销售预测'].map(f => (
                    <div key={f} className="px-3 py-1.5 rounded-lg bg-white/40 dark:bg-white/5 text-slate-600 dark:text-slate-300">{f}</div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Toast notification */}
        {toast && (
          <div className="fixed bottom-6 left-1/2 -translate-x-1/2 px-5 py-2.5 rounded-xl glass-strong text-sm font-medium
                          shadow-xl z-50 animate-slide-up">
            {toast}
          </div>
        )}
      </div>
    </div>
  );
}
