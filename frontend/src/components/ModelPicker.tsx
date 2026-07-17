import React, { useState, useEffect } from 'react';
import { fetchModels } from '../api/client';

interface ModelPickerProps {
  provider: string;
  apiKey: string;
  baseUrl?: string;
  value: string;
  onChange: (model: string) => void;
}

export const SUGGESTIONS: Record<string, string[]> = {
  openai: ['gpt-4o', 'gpt-4o-mini', 'gpt-4-turbo', 'gpt-3.5-turbo'],
  gemini: ['gemini-2.0-flash', 'gemini-1.5-flash', 'gemini-1.5-pro'],
  openrouter: ['google/gemini-2.0-flash-001', 'openai/gpt-4o-mini', 'anthropic/claude-3.5-sonnet'],
  kilo: ['google/gemini-2.0-flash', 'openai/gpt-4o-mini', 'anthropic/claude-3.5-sonnet'],
  lmstudio: ['llama-3.2-3b-instruct', 'llama-3.1-8b-instruct', 'qwen2.5-7b-instruct'],
  ollama: ['llama3.2:3b', 'llama3.1:8b', 'mistral:7b']
};

export const ModelPicker: React.FC<ModelPickerProps> = ({ provider, apiKey, baseUrl, value, onChange }) => {
  const [fetchedModels, setFetchedModels] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [filter, setFilter] = useState('');

  useEffect(() => {
    setFetchedModels([]);
    setError(null);
    setFilter('');
  }, [provider]);

  const handleFetch = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchModels({ provider, api_key: apiKey, base_url: baseUrl });
      if (data.error) {
        setError(data.error);
      } else {
        setFetchedModels(data.models || []);
      }
    } catch (e: any) {
      setError(e.message || 'Failed to fetch models');
    } finally {
      setLoading(false);
    }
  };

  const currentSuggestions = SUGGESTIONS[provider] || [];
  const listToFilter = fetchedModels.length > 0 ? fetchedModels : currentSuggestions;
  const filteredList = listToFilter.filter((m) => m.toLowerCase().includes(filter.toLowerCase()));

  return (
    <div className="mb-3">
      <label className="form-label fw-semibold">Model Selection</label>
      <div className="input-group mb-2">
        <input
          type="text"
          className="form-control"
          placeholder="Enter model name (e.g. gpt-4o-mini)"
          value={value}
          onChange={(e) => onChange(e.target.value)}
        />
        {['openai', 'gemini', 'openrouter', 'kilo', 'ollama'].includes(provider) && (
          <button className="btn btn-outline-secondary" type="button" onClick={handleFetch} disabled={loading}>
            {loading ? 'Fetching...' : 'Fetch List'}
          </button>
        )}
      </div>

      {error && <div className="text-danger small mb-2">Error: {error}</div>}

      <div className="card p-2 bg-light">
        <div className="d-flex align-items-center justify-content-between mb-2">
          <small className="fw-semibold text-muted">
            {fetchedModels.length > 0 ? 'Live Model List' : 'Quick Suggestions'}
          </small>
          <input
            type="text"
            className="form-control form-control-sm w-50"
            placeholder="Filter models..."
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
          />
        </div>
        <div className="d-flex flex-wrap gap-1" style={{ maxHeight: '120px', overflowY: 'auto' }}>
          {filteredList.map((m) => (
            <button
              key={m}
              type="button"
              className={`btn btn-sm ${value === m ? 'btn-primary' : 'btn-outline-dark bg-white'}`}
              style={{ fontSize: '0.72rem', padding: '0.15rem 0.4rem' }}
              onClick={() => onChange(m)}
            >
              {m}
            </button>
          ))}
          {filteredList.length === 0 && (
            <small className="text-muted p-1">No matching models</small>
          )}
        </div>
      </div>
    </div>
  );
};

export default ModelPicker;
