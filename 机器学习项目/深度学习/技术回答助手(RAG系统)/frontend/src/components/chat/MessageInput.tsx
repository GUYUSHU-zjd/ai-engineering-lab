import { useState, useRef, useEffect, type KeyboardEvent } from "react";

const MAX_LENGTH = 4096;

interface Props {
  onSend: (text: string) => void;
  disabled?: boolean;
}

export function MessageInput({ onSend, disabled }: Props) {
  const [text, setText] = useState("");
  const inputRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    if (!disabled) inputRef.current?.focus();
  }, [disabled]);

  const send = () => {
    const trimmed = text.trim();
    if (!trimmed || disabled) return;
    onSend(trimmed);
    setText("");
    if (inputRef.current) inputRef.current.style.height = "auto";
  };

  const onKeyDown = (e: KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      send();
    }
  };

  const charCount = text.length;
  const isNearLimit = charCount > MAX_LENGTH * 0.85;

  return (
    <div className="space-y-2">
      <div className="flex items-end gap-2.5">
        <textarea
          ref={inputRef}
          value={text}
          onChange={(e) => {
            if (e.target.value.length <= MAX_LENGTH) setText(e.target.value);
            const el = e.target;
            el.style.height = "auto";
            el.style.height = Math.min(el.scrollHeight, 160) + "px";
          }}
          onKeyDown={onKeyDown}
          placeholder="输入问题… Enter 发送 · Shift+Enter 换行"
          disabled={disabled}
          rows={1}
          maxLength={MAX_LENGTH}
          className="flex-1 resize-none bg-surface-input border border-border-subtle rounded-xl px-4 py-2.5
                     text-sm text-text-primary placeholder-text-muted
                     outline-none focus:border-accent-gold/40 focus:ring-1 focus:ring-accent-gold/20
                     transition-all duration-200 disabled:opacity-40 font-sans"
        />
        <button
          onClick={send}
          disabled={disabled || !text.trim()}
          className={`shrink-0 w-10 h-10 flex items-center justify-center rounded-xl transition-all duration-200 ${
            disabled || !text.trim()
              ? "bg-surface-card text-text-muted border border-border-subtle cursor-not-allowed"
              : "bg-accent-gold/15 text-accent-gold border border-accent-gold/25 hover:bg-accent-gold/20 hover:border-accent-gold/40 active:scale-95"
          }`}
        >
          {disabled ? (
            <span className="flex gap-0.5">
              <span className="w-1 h-1 bg-text-muted rounded-full animate-pulse-dot" />
              <span className="w-1 h-1 bg-text-muted rounded-full animate-pulse-dot" style={{ animationDelay: "0.2s" }} />
              <span className="w-1 h-1 bg-text-muted rounded-full animate-pulse-dot" style={{ animationDelay: "0.4s" }} />
            </span>
          ) : (
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
              <path d="M2 8l12-6-6 12-2-4-4-2z" fill="currentColor" />
              <path d="M8 2l-2 8 4-2 2 2V2z" fill="rgba(0,0,0,0.15)" />
            </svg>
          )}
        </button>
      </div>

      {/* 底部信息 */}
      <div className="flex items-center justify-between px-1">
        <span className="text-2xs text-text-muted">
          Shift+Enter 换行 · 基于文档生成 · 答案仅供参考
        </span>
        <span
          className={`text-2xs font-mono transition-colors ${
            isNearLimit ? "text-accent-gold" : "text-text-muted"
          }`}
        >
          {charCount}/{MAX_LENGTH}
        </span>
      </div>
    </div>
  );
}
