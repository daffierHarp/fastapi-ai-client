import { describe, test, expect, beforeEach } from 'vitest';
import { loadConfig, saveConfig, clearConfig } from '../storage/config';

describe('Local Storage Config Helpers', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  test('loadConfig should return defaults when storage is empty', () => {
    const config = loadConfig();
    expect(config.provider).toBe('openai');
    expect(config.model).toBe('gpt-4o-mini');
    expect(config.apiKey).toBe('');
    expect(config.useSearch).toBe(false);
    expect(config.thinking).toBe('low');
  });

  test('saveConfig should merge partial updates and save them', () => {
    saveConfig({ provider: 'gemini', apiKey: 'test-api-key' });
    
    const config = loadConfig();
    expect(config.provider).toBe('gemini');
    expect(config.apiKey).toBe('test-api-key');
    expect(config.model).toBe('gpt-4o-mini'); // unchanged
  });

  test('clearConfig should remove item from localStorage', () => {
    saveConfig({ provider: 'ollama', apiKey: 'none' });
    expect(loadConfig().provider).toBe('ollama');

    clearConfig();
    expect(loadConfig().provider).toBe('openai'); // reset to default
  });
});
