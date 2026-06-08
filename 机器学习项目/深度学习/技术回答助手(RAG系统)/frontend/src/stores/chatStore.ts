import { create } from "zustand";
import type { Conversation, Message, DomainInfo } from "../types";

interface ChatState {
  conversations: Conversation[];
  activeId: string | null;
  domain: string;
  agentic: boolean;
  streaming: boolean;

  setDomain: (d: string) => void;
  setAgentic: (a: boolean) => void;
  setStreaming: (s: boolean) => void;
  newConversation: (domain: string) => string;
  deleteConversation: (id: string) => void;
  addMessage: (convId: string, msg: Message) => void;
  updateLastAssistant: (convId: string, content: string, sources?: Message["sources"]) => void;
  getActive: () => Conversation | undefined;
  setActive: (id: string) => void;
}

function genId() {
  return Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
}

const DEMO_TITLES = [
  "LangChain Agent 创建",
  "LCEL 用法",
  "RAG 实现方案",
  "Prompt 模板设计",
  "工具调用",
];

export const useChatStore = create<ChatState>((set, get) => ({
  conversations: [],
  activeId: null,
  domain: "langchain",
  agentic: false,
  streaming: false,

  setDomain: (d) => set({ domain: d }),
  setAgentic: (a) => set({ agentic: a }),
  setStreaming: (s) => set({ streaming: s }),

  newConversation: (domain) => {
    const id = genId();
    const title = DEMO_TITLES[Math.floor(Math.random() * DEMO_TITLES.length)];
    const conv: Conversation = {
      id, title, domain, messages: [],
      createdAt: Date.now(), updatedAt: Date.now(),
    };
    set((s) => ({
      conversations: [conv, ...s.conversations],
      activeId: id,
    }));
    return id;
  },

  deleteConversation: (id) =>
    set((s) => ({
      conversations: s.conversations.filter((c) => c.id !== id),
      activeId: s.activeId === id ? null : s.activeId,
    })),

  addMessage: (convId, msg) =>
    set((s) => ({
      conversations: s.conversations.map((c) =>
        c.id === convId
          ? { ...c, messages: [...c.messages, msg], updatedAt: Date.now() }
          : c
      ),
    })),

  updateLastAssistant: (convId, content, sources) =>
    set((s) => ({
      conversations: s.conversations.map((c) => {
        if (c.id !== convId) return c;
        const msgs = [...c.messages];
        const last = msgs[msgs.length - 1];
        if (last?.role === "assistant") {
          msgs[msgs.length - 1] = { ...last, content, sources };
        }
        return { ...c, messages: msgs, updatedAt: Date.now() };
      }),
    })),

  getActive: () => {
    const { conversations, activeId } = get();
    return conversations.find((c) => c.id === activeId);
  },

  setActive: (id) => set({ activeId: id }),
}));
