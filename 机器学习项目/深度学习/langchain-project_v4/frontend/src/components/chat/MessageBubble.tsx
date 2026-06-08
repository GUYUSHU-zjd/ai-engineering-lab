import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
import { Avatar } from '@/components/Avatar';
import type { Message } from '@/types';

interface Props {
  message: Message;
  streaming?: boolean;
  toolStatus?: string;
}

export function MessageBubble({ message, streaming, toolStatus }: Props) {
  const isUser = message.role === 'user';
  const time = new Date(message.timestamp).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' });

  return (
    <div className={`flex gap-2.5 animate-fade-in ${isUser ? 'flex-row-reverse self-end' : 'self-start'}`}
         style={{ maxWidth: '82%' }}>
      {/* Avatar */}
      <Avatar role={message.role} />

      {/* Content */}
      <div className={`flex flex-col ${isUser ? 'items-end' : 'items-start'}`}>
        <div className={`px-4 py-2.5 rounded-2xl text-sm leading-relaxed break-words
          ${isUser
            ? 'bg-gradient-to-br from-primary-500 to-accent-500 text-white rounded-br-md shadow-[0_4px_12px_rgba(99,102,241,0.3)]'
            : 'glass-strong rounded-bl-md'
          }`}>
          {isUser ? (
            <p className="whitespace-pre-wrap">{message.content}</p>
          ) : (
            <div className="prose prose-sm dark:prose-invert max-w-none
              prose-headings:my-1.5 prose-p:my-1 prose-ul:my-1 prose-ol:my-1
              prose-li:my-0 prose-pre:my-2 prose-blockquote:my-2
              prose-table:text-xs prose-th:py-1.5 prose-td:py-1">
              <ReactMarkdown
                remarkPlugins={[remarkGfm, remarkMath]}
                rehypePlugins={[rehypeKatex]}
              >
                {message.content}
              </ReactMarkdown>
              {streaming && <span className="stream-cursor">▌</span>}
            </div>
          )}
        </div>

        {toolStatus && (
          <span className="text-xs text-primary-400 mt-1 px-2 py-0.5 bg-primary-500/5 rounded animate-fade-in">
            {toolStatus}
          </span>
        )}

        <span className="text-[10px] text-slate-400 dark:text-slate-500 mt-0.5 px-1">{time}</span>
      </div>
    </div>
  );
}
