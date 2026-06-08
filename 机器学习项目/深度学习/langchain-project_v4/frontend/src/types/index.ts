export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: number;
  toolStatus?: string;
}

export interface SSEEvent {
  type: 'token' | 'tool_start' | 'tool_end' | 'done' | 'error';
  content?: string;
  tool?: string;
}

export interface AppSettings {
  theme: 'light' | 'dark' | 'auto';
  primaryColor: string;
  background: 'default' | 'gradient' | 'minimal';
  autoScroll: boolean;
  enterBehavior: 'send' | 'newline';
  fontSize: number;
  componentOpacity: number;
  saveHistory: boolean;
  dataCollection: boolean;
  apiKey: string;
  historyLimit: number;
}

export type SettingsSection = 'appearance' | 'chat' | 'privacy' | 'api' | 'about';
