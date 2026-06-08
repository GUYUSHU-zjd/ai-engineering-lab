import { useSettingsStore } from '@/stores/settingsStore';
import { useEffect, useState } from 'react';

export function ThemeToggle() {
  const { settings, update } = useSettingsStore();
  const [isDark, setIsDark] = useState(document.documentElement.classList.contains('dark'));

  useEffect(() => {
    const obs = new MutationObserver(() => {
      setIsDark(document.documentElement.classList.contains('dark'));
    });
    obs.observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
    return () => obs.disconnect();
  }, []);

  const toggle = () => {
    const next = isDark ? 'light' : 'dark';
    update({ theme: next });
  };

  return (
    <button
      onClick={toggle}
      className="fixed bottom-5 right-5 z-50 w-11 h-11 rounded-full glass-strong
                 flex items-center justify-center text-lg shadow-lg
                 hover:scale-110 hover:shadow-xl hover:shadow-primary-500/10
                 active:scale-95 transition-all duration-300"
    >
      {isDark ? '☀️' : '🌙'}
    </button>
  );
}
