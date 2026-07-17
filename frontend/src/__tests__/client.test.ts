import { describe, test, expect } from 'vitest';
import { parseSseLine } from '../api/client';

describe('API Client Helpers', () => {
  test('parseSseLine should parse a valid SSE data line containing JSON', () => {
    const sseLine = 'data: {"type": "content", "content": "Hello!"}';
    const result = parseSseLine(sseLine);
    expect(result).not.toBeNull();
    expect(result?.type).toBe('content');
    // We can cast the result to any to access content in test
    expect((result as any).content).toBe('Hello!');
  });

  test('parseSseLine should return null on invalid prefix', () => {
    const invalidLine = 'event: message';
    const result = parseSseLine(invalidLine);
    expect(result).toBeNull();
  });

  test('parseSseLine should return null on invalid JSON payload', () => {
    const badJson = 'data: {invalid json}';
    const result = parseSseLine(badJson);
    expect(result).toBeNull();
  });

  test('partial model filter logic should match case-insensitively', () => {
    const models = [
      'gpt-4o',
      'gpt-4o-mini',
      'gpt-4-turbo',
      'gemini-1.5-flash',
      'gemini-1.5-pro'
    ];
    
    const filterText = 'o-mini';
    const filtered = models.filter(m => m.toLowerCase().includes(filterText.toLowerCase()));
    expect(filtered).toEqual(['gpt-4o-mini']);

    const filterText2 = 'GEMINI';
    const filtered2 = models.filter(m => m.toLowerCase().includes(filterText2.toLowerCase()));
    expect(filtered2).toEqual(['gemini-1.5-flash', 'gemini-1.5-pro']);
  });
});
