import { MessageBubble } from './MessageBubble';
import type { Message } from '@/types';

interface Props {
  messages: Message[];
  streaming: string;
  toolStatus: string;
}

export function MessageList({ messages, streaming, toolStatus }: Props) {
  return (
    <div className="space-y-3.5">
      {messages.map(msg => (
        <MessageBubble key={msg.id} message={msg} />
      ))}
      {streaming && (
        <MessageBubble
          message={{ id: 'streaming', role: 'assistant', content: streaming, timestamp: Date.now() }}
          streaming
          toolStatus={toolStatus}
        />
      )}
    </div>
  );
}
