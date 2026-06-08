export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: number;
  sources?: SourceInfo[];
  fromAgentic?: boolean;
  stage?: string;
}

export interface SourceInfo {
  source: string;
  content_snippet: string;
}

export interface DomainInfo {
  id: string;
  name: string;
  description: string;
  icon: string;
  enabled: boolean;
}

export interface Conversation {
  id: string;
  title: string;
  messages: Message[];
  domain: string;
  createdAt: number;
  updatedAt: number;
}

export interface ChatRequest {
  question: string;
  domain: string;
  stream: boolean;
  verify: boolean;
  conversation_id: string;
  agentic: boolean;
}

export interface HealthStatus {
  status: string;
  version: string;
  components: Record<string, ComponentHealth>;
  detail?: Record<string, unknown>;
}

export interface ComponentHealth {
  status: string;
  message: string;
  latency_ms: number;
}

export type StreamEvent =
  | { type: "token"; data: string }
  | { type: "stage"; stage: string; msg: string }
  | { type: "done" }
  | { type: "error"; message: string };
