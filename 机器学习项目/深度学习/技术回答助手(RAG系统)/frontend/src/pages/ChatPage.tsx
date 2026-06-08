import { useEffect, useRef, useState } from "react";
import { ChatMessage } from "../components/chat/ChatMessage";
import { MessageInput } from "../components/chat/MessageInput";
import { StreamingIndicator } from "../components/chat/StreamingIndicator";
import { Welcome } from "../components/chat/Welcome";
import { useChatStore } from "../stores/chatStore";
import { useStreamResponse } from "../hooks/useStreamResponse";
import { useDomains } from "../api/useDomains";
import type { Message, SourceInfo } from "../types";

interface Props {
  onSourcesChange: (sources: SourceInfo[]) => void;
}

export function ChatPage({ onSourcesChange }: Props) {
  const store = useChatStore();
  const active = store.getActive();
  const messages = active?.messages || [];
  const { send } = useStreamResponse();
  const { domains } = useDomains();
  const [stage, setStage] = useState({ name: "", msg: "" });
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  useEffect(() => {
    if (!store.activeId) store.newConversation(store.domain);
  }, [store.activeId]);

  const handleSend = async (text: string) => {
    let convId = store.activeId;
    if (!convId) convId = store.newConversation(store.domain);

    // 首次对话 → 用前15字自动命名
    if (active && active.title.startsWith("新对话") && active.messages.length === 0) {
      const title = text.slice(0, 18).replace(/\n/g, " ");
      active.title = title;
    }

    const userMsg: Message = {
      id: Date.now().toString(36),
      role: "user",
      content: text,
      timestamp: Date.now(),
    };
    store.addMessage(convId, userMsg);

    const assistantMsg: Message = {
      id: (Date.now() + 1).toString(36),
      role: "assistant",
      content: "",
      timestamp: Date.now(),
    };
    store.addMessage(convId, assistantMsg);
    store.setStreaming(true);
    setStage({ name: "retrieving", msg: "检索相关文档…" });

    let fullContent = "";
    let caughtSources: SourceInfo[] = [];

    await send(
      {
        question: text,
        domain: store.domain,
        stream: true,
        verify: false,
        conversation_id: convId,
        agentic: store.agentic,
      },
      (token) => {
        fullContent += token;
        store.updateLastAssistant(convId, fullContent);
      },
      (name, msg) => setStage({ name, msg }),
      () => {
        store.updateLastAssistant(convId, fullContent, caughtSources);
        if (caughtSources.length > 0) onSourcesChange(caughtSources);
        store.setStreaming(false);
        setStage({ name: "", msg: "" });
      },
      (err) => {
        store.updateLastAssistant(convId, `请求失败，请重试\n\n> ${err}`, caughtSources);
        store.setStreaming(false);
        setStage({ name: "", msg: "" });
      }
    );
  };

  return (
    <div className="h-full flex flex-col">
      <div className="flex-1 overflow-y-auto">
        {messages.length === 0 ? (
          <Welcome domain={store.domain} domains={domains} onSend={handleSend} />
        ) : (
          <div className="max-w-3xl mx-auto px-4 py-6 space-y-6">
            {messages.map((msg) => (
              <ChatMessage
                key={msg.id}
                message={msg}
                onSourceClick={(sources) => sources && onSourcesChange(sources)}
              />
            ))}
            {store.streaming && stage.name && (
              <StreamingIndicator stage={stage.name} message={stage.msg} />
            )}
            <div ref={bottomRef} />
          </div>
        )}
      </div>

      <div className="shrink-0 border-t border-border-subtle bg-surface-raised/80 backdrop-blur-sm">
        <div className="max-w-3xl mx-auto px-4 py-3">
          <MessageInput onSend={handleSend} disabled={store.streaming} />
        </div>
      </div>
    </div>
  );
}
