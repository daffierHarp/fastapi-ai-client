export interface ToolChatMessage {
  role: 'user' | 'assistant' | 'system' | 'tool';
  content: string;
}

export interface ToolChatRequest {
  history: ToolChatMessage[];
  user_query: string;
  conversation_id?: string;
  use_search?: boolean;
  thinking?: 'disabled' | 'low' | 'mid' | 'high';
  provider: string;
  model: string;
  api_key: string;
  base_url?: string;
}

export interface AiTestSettingsRequest {
  provider: string;
  model?: string;
  api_key: string;
  base_url?: string;
}

export interface AiTestSettingsResponse {
  success: boolean;
  message: string;
  error_details?: string;
}

export interface AiModelsRequest {
  provider: string;
  api_key: string;
  base_url?: string;
}

export interface AiModelsResponse {
  models: string[];
  source: string;
  note?: string;
  error?: string;
}

export interface AiClientConfig {
  provider: string;
  apiKey: string;
  model: string;
  baseUrl?: string;
  useSearch: boolean;
  thinking: 'disabled' | 'low' | 'mid' | 'high';
}

export type SseFrame =
  | { type: 'progress'; message: string }
  | { type: 'content'; content: string }
  | { type: 'artifact'; tool: string; data: any }
  | { type: 'error'; message: string }
  | { type: 'metadata'; cost: number; conversation_id: string }
  | { type: 'done' };
