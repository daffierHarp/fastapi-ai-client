import React from 'react';

interface ProviderSelectProps {
  value: string;
  onChange: (provider: string) => void;
}

export const PROVIDERS = [
  { id: 'openai', name: 'OpenAI', type: 'cloud', desc: 'Direct access to GPT-4o, GPT-4o-mini, and reasoning models.' },
  { id: 'gemini', name: 'Gemini', type: 'cloud', desc: 'Google Generative Language API (via OpenAI-compatible mode).' },
  { id: 'openrouter', name: 'OpenRouter', type: 'gateway', desc: 'Multi-provider gateway mapping to dozens of LLMs.' },
  { id: 'kilo', name: 'Kilo AI', type: 'gateway', desc: 'High-speed AI Gateway for Gemini, Claude, and Llama.' },
  { id: 'lmstudio', name: 'LM Studio', type: 'local', desc: 'Local model server running on http://localhost:1234.' },
  { id: 'ollama', name: 'Ollama', type: 'local', desc: 'Local Ollama service running on http://localhost:11434.' }
];

export const ProviderSelect: React.FC<ProviderSelectProps> = ({ value, onChange }) => {
  return (
    <div className="mb-3">
      <label className="form-label fw-semibold">Select AI Provider</label>
      <div className="row g-2">
        {PROVIDERS.map((prov) => {
          const isSelected = value === prov.id;
          return (
            <div className="col-md-6" key={prov.id}>
              <div
                className={`card h-100 p-3 border-2 transition-all`}
                onClick={() => onChange(prov.id)}
                style={{
                  cursor: 'pointer',
                  borderColor: isSelected ? '#0d6efd' : '#dee2e6',
                  backgroundColor: isSelected ? '#f8f9fa' : '#ffffff',
                  boxShadow: isSelected ? '0 0.125rem 0.25rem rgba(13, 110, 253, 0.075)' : 'none',
                  transition: 'border-color 0.15s ease-in-out, background-color 0.15s ease-in-out'
                }}
              >
                <div className="d-flex align-items-center justify-content-between mb-1">
                  <h6 className="mb-0 fw-bold">{prov.name}</h6>
                  <span
                    className={`badge px-2 py-1 ${
                      prov.type === 'cloud'
                        ? 'bg-info text-dark'
                        : prov.type === 'gateway'
                        ? 'bg-warning text-dark'
                        : 'bg-secondary text-white'
                    }`}
                    style={{ fontSize: '0.7rem', textTransform: 'uppercase' }}
                  >
                    {prov.type}
                  </span>
                </div>
                <small className="text-muted" style={{ fontSize: '0.78rem' }}>
                  {prov.desc}
                </small>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default ProviderSelect;
