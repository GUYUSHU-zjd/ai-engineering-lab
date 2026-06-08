import { storage } from './storage';
import type { SSEEvent, AppSettings } from '@/types';

const BASE = '/api/v1';

export async function* chatStream(message: string): AsyncGenerator<SSEEvent> {
  const settings = storage.get<Partial<AppSettings>>('app_settings', {});
  const res = await fetch(`${BASE}/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      ...(settings.apiKey && { Authorization: `Bearer ${settings.apiKey}` }),
    },
    body: JSON.stringify({ message }),
  });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);

  const reader = res.body!.getReader();
  const decoder = new TextDecoder();
  let buffer = '';

  try {
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const parts = buffer.split('\n\n');
      buffer = parts.pop() || '';
      for (const part of parts) {
        if (part.startsWith('data: ')) {
          try {
            const event: SSEEvent = JSON.parse(part.slice(6));
            yield event;
            if (event.type === 'done' || event.type === 'error') return;
          } catch { /* skip malformed */ }
        }
      }
    }
  } finally {
    reader.releaseLock();
  }
}

export async function healthCheck() {
  const res = await fetch(`${BASE}/health`);
  return res.json();
}

export async function fetchModelInfo(path: string) {
  const res = await fetch(`${BASE}${path}`);
  return res.json();
}
