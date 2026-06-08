import { useEffect, useRef, useState } from "react";
import { ChatMessage } from "../components/chat/ChatMessage";
import { MessageInput } from "../components/chat/MessageInput";
import { StreamingIndicator } from "../components/chat/StreamingIndicator";
import { Citations } from "../components/chat/Citations";
import { useChatStore } from "../stores/chatStore";
import { useStreamResponse } from "../hooks/useStreamResponse";
import type { Message, SourceInfo } from "../types";

export function ChatPage() {
  const store = useChatStore();
  const active = store.getActive();
  const messages = active?.messages || [];
  const { send } = useStreamResponse();

  const [stage, setStage] = useState({ name: "", msg: "" });
  const [showCitations, setShowCitations] = useState(false);
  const [citSources, setCitSources] = useState<SourceInfo[]>([]);
  const bottomRef = useRef<HTMLDivElement>(null);

  // 自动滚动
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  // 无活跃会话时自动创建
  useEffect(() => {
    if (!store.activeId) {
      store.newConversation(store.domain);
    }
  }, [store.activeId]);

  const handleSend = async (text: string) => {
    let convId = store.activeId;
    if (!convId) {
      convId = store.newConversation(store.domain);
    }

    // 用户消息
    const userMsg: Message = {
      id: Date.now().toString(36),
      role: "user",
      content: text,
      timestamp: Date.now(),
    };
    store.addMessage(convId, userMsg);

    // 助手消息（占位）
    const assistantMsg: Message = {
      id: (Date.now() + 1).toString(36),
      role: "assistant",
      content: "",
      timestamp: Date.now(),
    };
    store.addMessage(convId, assistantMsg);
    store.setStreaming(true);
    setStage({ name: "retrieving", msg: "检索相关文档..." });

    let fullContent = "";
    const sources: SourceInfo[] = [];

    await send(
      {
        question: text,
        domain: store.domain,
        stream: true,
        verify: false,
        conversation_id: convId,
        agentic: store.agentic,
      },
      // onToken
      (token) => {
        fullContent += token;
        store.updateLastAssistant(convId, fullContent);
      },
      // onStage
      (name, msg) => setStage({ name, msg }),
      // onDone
      () => {
        store.updateLastAssistant(convId, fullContent, sources);
        store.setStreaming(false);
        setStage({ name: "", msg: "" });
      },
      // onError
      (err) => {
        store.updateLastAssistant(convId, `❌ 错误: ${err}`, sources);
        store.setStreaming(false);
        setStage({ name: "", msg: "" });
      }
    );
  };

  return (
    <div className="h-full flex flex-col">
      {/* 消息列表 */}
      <div className="flex-1 overflow-y-auto px-4 py-6 space-y-5">
        {messages.length === 0 && (
          <div className="flex items-center justify-center h-full">
            <div className="text-center space-y-4">
              <p className="text-4xl">🤖</p>
              <p className="text-text-secondary">输入技术问题开始对话</p>
              <div className="flex flex-wrap gap-2 justify-center">
                {["什么是 LCEL？", "如何创建 Agent？", "RAG 如何实现？"].map(
                  (q) => (
                    <button
                      key={q}
                      onClick={() => handleSend(q)}
                      className="text-xs bg-bg-secondary border border-bg-card px-3 py-1.5 rounded-lg hover:border-accent-primary transition-colors"
                    >
                      {q}
                    </button>
                  )
                )}
              </div>
            </div>
          </div>
        )}

        {messages.map((msg) => (
          <ChatMessage key={msg.id} message={msg} />
        ))}

        {/* 流式阶段指示 */}
        {store.streaming && stage.name && (
          <StreamingIndicator stage={stage.name} message={stage.msg} />
        )}

        <div ref={bottomRef} />
      </div>

      {/* 输入区 */}
      <div className="shrink-0 border-t border-bg-card bg-bg-secondary p-4">
        <MessageInput
          onSend={handleSend}
          disabled={store.streaming}
        />
      </div>

      {/* 引用面板 */}
      <Citations
        sources={citSources}
        visible={showCitations}
        onClose={() => setShowCitations(false)}
      />
    </div>
  );
}
