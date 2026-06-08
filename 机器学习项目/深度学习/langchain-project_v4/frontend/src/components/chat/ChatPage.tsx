import { useState, useCallback, useRef, useEffect } from 'react';
import { Sidebar } from './Sidebar';
import { MessageList } from './MessageList';
import { ChatInput } from './ChatInput';
import { WelcomeScreen } from './WelcomeScreen';
import { chatStream } from '@/lib/api';
import { storage } from '@/lib/storage';
import { useSettingsStore } from '@/stores/settingsStore';
import type { Message, SSEEvent } from '@/types';

export function ChatPage() {
  const [messages, setMessages] = useState<Message[]>(() => {
    const s = useSettingsStore.getState().settings;
    if (!s.saveHistory) return [];
    return storage.get<Message[]>('chat_history', []);
  });
  const [streaming, setStreaming] = useState('');
  const [toolStatus, setToolStatus] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesContainerRef = useRef<HTMLDivElement>(null);
  const [userScrolledUp, setUserScrolledUp] = useState(false);
  const settings = useSettingsStore(s => s.settings);

  // 检测用户是否手动上翻
  const handleScroll = useCallback(() => {
    const el = messagesContainerRef.current;
    if (!el) return;
    const distFromBottom = el.scrollHeight - el.scrollTop - el.clientHeight;
    setUserScrolledUp(distFromBottom > 80);
  }, []);

  // 自动滚动：流式中瞬间跳到底，结束后平滑过渡；用户上翻时暂停
  useEffect(() => {
    if (!settings.autoScroll || userScrolledUp) return;
    const el = messagesContainerRef.current;
    if (!el) return;
    const behavior: ScrollBehavior = streaming ? 'auto' : 'smooth';
    el.scrollTo({ top: el.scrollHeight, behavior });
  }, [messages, streaming, settings.autoScroll, userScrolledUp]);

  // 新对话开始时重置上翻状态
  useEffect(() => {
    if (messages.length === 0) setUserScrolledUp(false);
  }, [messages.length]);

  const saveHistory = useCallback((msgs: Message[]) => {
    if (settings.saveHistory) {
      storage.set('chat_history', msgs.slice(-settings.historyLimit));
    }
  }, [settings.saveHistory, settings.historyLimit]);

  const send = useCallback(async (text: string) => {
    const userMsg: Message = { id: Date.now().toString(), role: 'user', content: text, timestamp: Date.now() };
    const next = [...messages, userMsg];
    setMessages(next);
    saveHistory(next);
    setIsLoading(true);
    setStreaming('');
    setToolStatus('');

    let full = '';
    const assistantId = (Date.now() + 1).toString();
    try {
      for await (const event of chatStream(text)) {
        switch (event.type) {
          case 'token':
            full += event.content || '';
            setStreaming(full);
            break;
          case 'tool_start':
            setToolStatus(`🔧 正在调用 ${event.tool}...`);
            break;
          case 'tool_end':
            setToolStatus('');
            break;
          case 'error':
            full = event.content || '抱歉，处理请求时出现了问题。';
            setStreaming(full);
            break;
        }
      }
    } catch (e) {
      if (!full) full = '抱歉，网络连接出现问题，请稍后再试。';
      setStreaming(full);
    }

    if (full) {
      const assistantMsg: Message = { id: assistantId, role: 'assistant', content: full, timestamp: Date.now() };
      const final = [...next, assistantMsg];
      setMessages(final);
      saveHistory(final);
    }
    setStreaming('');
    setToolStatus('');
    setIsLoading(false);
  }, [messages, saveHistory]);

  const clearChat = useCallback(() => {
    setMessages([]);
    storage.remove('chat_history');
  }, []);

  return (
    <div className="grid grid-cols-[230px_1fr] gap-4 h-[calc(100vh-64px)] max-md:grid-cols-1">
      <Sidebar onSend={send} />
      <div className="glass rounded-2xl flex flex-col overflow-hidden">
        <div ref={messagesContainerRef} onScroll={handleScroll}
             className="flex-1 overflow-y-auto px-5 py-4 flex flex-col">
          {messages.length === 0 && !streaming ? (
            <WelcomeScreen onSend={send} />
          ) : (
            <MessageList messages={messages} streaming={streaming} toolStatus={toolStatus} />
          )}
        </div>
        <ChatInput onSend={send} isLoading={isLoading} onClear={clearChat} hasMessages={messages.length > 0} />
      </div>
    </div>
  );
}
