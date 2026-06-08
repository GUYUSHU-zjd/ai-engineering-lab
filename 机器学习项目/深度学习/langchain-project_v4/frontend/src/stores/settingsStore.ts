import { create } from 'zustand';
import { storage } from '@/lib/storage';
import type { AppSettings } from '@/types';

const DEFAULTS: AppSettings = {
  theme: 'auto', primaryColor: '#6366f1', background: 'default',
  autoScroll: true, enterBehavior: 'send', fontSize: 16,
  componentOpacity: 100, saveHistory: true, dataCollection: false,
  apiKey: '', historyLimit: 50,
};

function loadSettings(): AppSettings {
  const saved = storage.get<Partial<AppSettings>>('app_settings', {});
  return { ...DEFAULTS, ...saved };
}

function shadeColor(color: string, pct: number): string {
  const num = parseInt(color.slice(1), 16);
  const r = Math.min(255, Math.max(0, ((num >> 16) + (num >> 16) * pct / 100)));
  const g = Math.min(255, Math.max(0, (((num >> 8) & 0xff) + ((num >> 8) & 0xff) * pct / 100)));
  const b = Math.min(255, Math.max(0, ((num & 0xff) + (num & 0xff) * pct / 100)));
  return `#${Math.round(r).toString(16).padStart(2, '0')}${Math.round(g).toString(16).padStart(2, '0')}${Math.round(b).toString(16).padStart(2, '0')}`;
}

function applyToDOM(s: AppSettings) {
  const root = document.documentElement;

  // Theme (class-based for Tailwind dark mode)
  const isDark = s.theme === 'dark' || (s.theme === 'auto' && window.matchMedia('(prefers-color-scheme:dark)').matches);
  root.classList.toggle('dark', isDark);

  // Primary color
  root.style.setProperty('--color-primary', s.primaryColor);
  root.style.setProperty('--color-primary-light', shadeColor(s.primaryColor, 20));
  root.style.setProperty('--color-primary-dark', shadeColor(s.primaryColor, -20));

  // Font size
  const fs = s.fontSize;
  root.style.setProperty('--font-size-base', fs + 'px');
  root.style.fontSize = fs + 'px';

  // Component opacity
  root.style.setProperty('--component-bg-opacity', String(s.componentOpacity / 100));

  // Background
  root.setAttribute('data-background', s.background);
}

interface SettingsState {
  settings: AppSettings;
  update: (partial: Partial<AppSettings>) => void;
  reset: () => void;
  apply: () => void;
}

export const useSettingsStore = create<SettingsState>((set, get) => ({
  settings: loadSettings(),
  update: (partial) => {
    const next = { ...get().settings, ...partial };
    storage.set('app_settings', next);
    set({ settings: next });
    applyToDOM(next);
    window.dispatchEvent(new CustomEvent('settings-changed', { detail: next }));
  },
  reset: () => {
    storage.set('app_settings', DEFAULTS);
    set({ settings: DEFAULTS });
    applyToDOM(DEFAULTS);
  },
  apply: () => applyToDOM(get().settings),
}));

// Apply on load
applyToDOM(loadSettings());

// System theme listener
window.matchMedia('(prefers-color-scheme:dark)').addEventListener('change', () => {
  const { settings, apply } = useSettingsStore.getState();
  if (settings.theme === 'auto') apply();
});
