import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import ProviderSelect from '../components/ProviderSelect';
import ModelPicker from '../components/ModelPicker';
import { loadConfig, saveConfig } from '../storage/config';
import { testConnection } from '../api/client';
import { AiClientConfig } from '../types';

export const SetupPage: React.FC = () => {
  const navigate = useNavigate();
  const [config, setConfig] = useState<AiClientConfig>(loadConfig());
  const [testResult, setTestResult] = useState<{ success: boolean; message: string } | null>(null);
  const [testing, setTesting] = useState(false);
  const [saved, setSaved] = useState(false);

  const isLocal = config.provider === 'lmstudio' || config.provider === 'ollama';

  const handleProviderChange = (provider: string) => {
    let defaultModel = 'gpt-4o-mini';
    let defaultUrl = '';
    if (provider === 'gemini') defaultModel = 'gemini-1.5-flash';
    else if (provider === 'openrouter') defaultModel = 'google/gemini-2.0-flash-001';
    else if (provider === 'kilo') defaultModel = 'google/gemini-2.0-flash';
    else if (provider === 'lmstudio') {
      defaultModel = 'llama-3.2-3b-instruct';
      defaultUrl = 'http://localhost:1234/v1';
    } else if (provider === 'ollama') {
      defaultModel = 'llama3.2';
      defaultUrl = 'http://localhost:11434';
    }

    setConfig((prev) => ({
      ...prev,
      provider,
      model: defaultModel,
      baseUrl: defaultUrl,
      apiKey: provider === prev.provider ? prev.apiKey : ''
    }));
    setTestResult(null);
    setSaved(false);
  };

  const handleTest = async () => {
    setTesting(true);
    setTestResult(null);
    try {
      const res = await testConnection({
        provider: config.provider,
        model: config.model,
        api_key: config.apiKey,
        base_url: config.baseUrl,
      });
      setTestResult({ success: res.success, message: res.message });
    } catch (e: any) {
      setTestResult({ success: false, message: e.message || 'Verification request failed' });
    } finally {
      setTesting(false);
    }
  };

  const handleSave = (e: React.FormEvent) => {
    e.preventDefault();
    saveConfig(config);
    setSaved(true);
  };

  return (
    <div className="container animate-fade-in" style={{ maxWidth: '720px' }}>
      <div className="card shadow border-0 p-4 rounded-4">
        <h3 className="fw-bold mb-4 d-flex align-items-center gap-2">
          <span>⚙️</span> AI Provider Setup
        </h3>
        
        <form onSubmit={handleSave}>
          <ProviderSelect value={config.provider} onChange={handleProviderChange} />

          {isLocal ? (
            <div className="mb-3">
              <label className="form-label fw-semibold">Local Server Base URL</label>
              <input
                type="text"
                className="form-control"
                placeholder={config.provider === 'lmstudio' ? 'http://localhost:1234/v1' : 'http://localhost:11434'}
                value={config.baseUrl || ''}
                onChange={(e) => setConfig({ ...config, baseUrl: e.target.value })}
              />
            </div>
          ) : (
            <div className="mb-3">
              <label className="form-label fw-semibold">API Key</label>
              <input
                type="password"
                className="form-control"
                placeholder={`Enter your ${config.provider} API key`}
                value={config.apiKey}
                onChange={(e) => setConfig({ ...config, apiKey: e.target.value })}
                required={!isLocal}
              />
            </div>
          )}

          <ModelPicker
            provider={config.provider}
            apiKey={config.apiKey}
            baseUrl={config.baseUrl}
            value={config.model}
            onChange={(model) => setConfig({ ...config, model })}
          />

          <div className="row mb-3">
            <div className="col-md-6 mb-3 mb-md-0">
              <label className="form-label fw-semibold">Thinking Level</label>
              <select
                className="form-select"
                value={config.thinking}
                onChange={(e) => setConfig({ ...config, thinking: e.target.value as any })}
              >
                <option value="disabled">Disabled (Concise, direct)</option>
                <option value="low">Low (Light reasoning)</option>
                <option value="mid">Mid (Balanced reasoning)</option>
                <option value="high">High (Deep reasoning)</option>
              </select>
            </div>
            
            <div className="col-md-6 d-flex align-items-end">
              <div className="form-check form-switch mb-2">
                <input
                  className="form-check-input"
                  type="checkbox"
                  role="switch"
                  id="searchToggle"
                  checked={config.useSearch}
                  onChange={(e) => setConfig({ ...config, useSearch: e.target.checked })}
                />
                <label className="form-check-label fw-semibold" htmlFor="searchToggle">
                  Enable Web Search (where supported)
                </label>
              </div>
            </div>
          </div>

          {testResult && (
            <div className={`alert ${testResult.success ? 'alert-success' : 'alert-danger'} mb-3 shadow-sm`} role="alert">
              {testResult.message}
            </div>
          )}

          <div className="d-flex gap-2 justify-content-end mt-4 pt-2 border-top">
            <button type="button" className="btn btn-outline-secondary px-3" onClick={handleTest} disabled={testing}>
              {testing ? 'Testing...' : 'Test Connection'}
            </button>
            <button type="submit" className="btn btn-success px-4">
              Save Config
            </button>
            <button
              type="button"
              className="btn btn-primary px-4 d-flex align-items-center gap-1"
              onClick={() => navigate('/chat')}
              disabled={!saved && !loadConfig().apiKey && !isLocal}
            >
              Go to Chat 💬
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default SetupPage;
