import { AiClientConfig } from '../types';

const STORAGE_KEY = 'ai-client-config';

const DEFAULT_CONFIG: AiClientConfig = {
  provider: 'openai',
  apiKey: '',
  model: 'gpt-4o-mini',
  baseUrl: '',
  useSearch: false,
  thinking: 'low',
};

export function loadConfig(): AiClientConfig {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return DEFAULT_CONFIG;
    return { ...DEFAULT_CONFIG, ...JSON.parse(raw) };
  } catch (e) {
    console.error('Failed to load config from storage', e);
    return DEFAULT_CONFIG;
  }
}

export function saveConfig(partial: Partial<AiClientConfig>): AiClientConfig {
  const current = loadConfig();
  const updated = { ...current, ...partial };
  localStorage.setItem(STORAGE_KEY, JSON.stringify(updated));
  return updated;
}

export function clearConfig(): void {
  localStorage.removeItem(STORAGE_KEY);
}
