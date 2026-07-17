import { AiTestSettingsRequest, AiTestSettingsResponse, AiModelsRequest, AiModelsResponse, ToolChatRequest, SseFrame } from '../types';

export const API_BASE = ''; // Uses proxy config in Vite dev mode

export async function testConnection(req: AiTestSettingsRequest): Promise<AiTestSettingsResponse> {
  const res = await fetch(`${API_BASE}/api/ai/test`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(req),
  });
  if (!res.ok) {
    const errorText = await res.text();
    throw new Error(errorText || `HTTP error ${res.status}`);
  }
  return res.json();
}

export async function fetchModels(req: AiModelsRequest): Promise<AiModelsResponse> {
  const res = await fetch(`${API_BASE}/api/ai/models`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(req),
  });
  if (!res.ok) {
    const errorText = await res.text();
    throw new Error(errorText || `HTTP error ${res.status}`);
  }
  return res.json();
}

export async function streamChat(req: ToolChatRequest, onEvent: (frame: SseFrame) => void): Promise<void> {
  const res = await fetch(`${API_BASE}/api/ai/tool-chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(req),
  });
  
  if (!res.ok) {
    const errorText = await res.text();
    throw new Error(errorText || `HTTP error ${res.status}`);
  }
  
  if (!res.body) {
    throw new Error('No response body received');
  }
  
  const reader = res.body.getReader();
  const decoder = new TextDecoder('utf-8');
  let buffer = '';
  
  try {
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      
      buffer += decoder.decode(value, { stream: true });
      const parts = buffer.split('\n\n');
      buffer = parts.pop() || '';
      
      for (const part of parts) {
        const line = part.trim();
        if (line.startsWith('data: ')) {
          try {
            const dataStr = line.slice(6).trim();
            if (dataStr) {
              const frame = JSON.parse(dataStr);
              onEvent(frame);
            }
          } catch (e) {
            console.error('Failed to parse SSE frame', e, line);
          }
        }
      }
    }
  } finally {
    reader.releaseLock();
  }
}
export function parseSseLine(line: string): SseFrame | null {
  if (!line.startsWith('data: ')) return null;
  try {
    return JSON.parse(line.slice(6).trim());
  } catch {
    return null;
  }
}
