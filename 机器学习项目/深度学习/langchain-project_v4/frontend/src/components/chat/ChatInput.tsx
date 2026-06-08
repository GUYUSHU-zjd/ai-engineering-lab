import { useState, useRef, useEffect, KeyboardEvent } from 'react';
import { useSettingsStore } from '@/stores/settingsStore';

interface Props {
  onSend: (text: string) => void;
  isLoading: boolean;
  onClear: () => void;
  hasMessages: boolean;
}

export function ChatInput({ onSend, isLoading, onClear, hasMessages }: Props) {
  const [text, setText] = useState('');
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const enterBehavior = useSettingsStore(s => s.settings.enterBehavior);

  useEffect(() => { inputRef.current?.focus(); }, [isLoading]);

  const send = () => {
    const trimmed = text.trim();
    if (!trimmed || isLoading) return;
    onSend(trimmed);
    setText('');
  };

  const onKeyDown = (e: KeyboardEvent) => {
    if (e.key === 'Enter') {
      if (enterBehavior === 'send' && !e.shiftKey) { e.preventDefault(); send(); }
      else if (enterBehavior === 'newline' && e.shiftKey) { e.preventDefault(); send(); }
    }
  };

  const autoResize = () => {
    const el = inputRef.current;
    if (el) { el.style.height = 'auto'; el.style.height = Math.min(el.scrollHeight, 120) + 'px'; }
  };

  return (
    <div className="border-t border-slate-200/60 dark:border-white/5 p-3 bg-white/30 dark:bg-white/[0.02] backdrop-blur">
      <div className="flex gap-2 items-end">
        <textarea
          ref={inputRef}
          value={text}
          onChange={e => { setText(e.target.value); autoResize(); }}
          onKeyDown={onKeyDown}
          placeholder="输入您的问题..."
          rows={1}
          className="flex-1 resize-none rounded-2xl px-4 py-2.5 text-sm bg-white/60 dark:bg-slate-900/50
                     backdrop-blur border border-slate-200/60 dark:border-white/10
                     focus:outline-none focus:border-primary-500/50 focus:ring-2 focus:ring-primary-500/10
                     placeholder:text-slate-400 dark:placeholder:text-slate-500
                     transition-all duration-200 min-h-[40px] max-h-[120px]"
        />
        <button
          onClick={send}
          disabled={!text.trim() || isLoading}
          className="px-5 py-2.5 rounded-2xl gradient-brand text-white text-sm font-medium
                     shadow-md shadow-primary-500/20 hover:shadow-lg hover:shadow-primary-500/30
                     disabled:opacity-40 disabled:cursor-not-allowed
                     active:scale-95 transition-all duration-200 shrink-0"
        >
          {isLoading ? '...' : '发送'}
        </button>
      </div>
      <div className="flex justify-between items-center mt-1.5 px-2">
        <span className="text-[11px] text-slate-400 dark:text-slate-500">
          Enter 发送 · Shift+Enter 换行
        </span>
        {hasMessages && (
          <button onClick={onClear} className="text-[11px] text-slate-400 hover:text-red-500 transition-colors">
            清除对话
          </button>
        )}
      </div>
    </div>
  );
}
