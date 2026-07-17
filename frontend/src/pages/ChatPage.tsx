import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { loadConfig } from '../storage/config';
import { streamChat } from '../api/client';
import ChatWindow from '../components/ChatWindow';
import { ToolChatMessage, SseFrame } from '../types';

export const ChatPage: React.FC = () => {
  const config = loadConfig();
  const [messages, setMessages] = useState<ToolChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  
  // Streaming state
  const [streamingText, setStreamingText] = useState('');
  const [streamingProgress, setStreamingProgress] = useState('');
  const [streamingArtifacts, setStreamingArtifacts] = useState<{ tool: string; data: any }[]>([]);
  const [cost, setCost] = useState(0);
  const [error, setError] = useState<string | null>(null);

  const hasConfig = !!config.apiKey || config.provider === 'lmstudio' || config.provider === 'ollama';

  const handleSend = async (queryText?: string) => {
    const textToSend = queryText || input;
    if (!textToSend.trim() || sending) return;

    setInput('');
    setError(null);
    setSending(true);
    setStreamingText('');
    setStreamingProgress('Thinking...');
    setStreamingArtifacts([]);

    const userMessage: ToolChatMessage = { role: 'user', content: textToSend };
    const updatedHistory = [...messages, userMessage];
    setMessages(updatedHistory);

    let accumulatedText = '';
    const accumulatedArtifacts: { tool: string; data: any }[] = [];

    try {
      await streamChat(
        {
          history: updatedHistory.slice(-12), // Keep last 12 messages like backend
          user_query: textToSend,
          provider: config.provider,
          model: config.model,
          api_key: config.apiKey,
          base_url: config.baseUrl,
          use_search: config.useSearch,
          thinking: config.thinking,
        },
        (frame: SseFrame) => {
          if (frame.type === 'progress') {
            setStreamingProgress(frame.message);
          } else if (frame.type === 'content') {
            setStreamingProgress('');
            accumulatedText += frame.content;
            setStreamingText(accumulatedText);
          } else if (frame.type === 'artifact') {
            accumulatedArtifacts.push({ tool: frame.tool, data: frame.data });
            setStreamingArtifacts([...accumulatedArtifacts]);
          } else if (frame.type === 'error') {
            setError(frame.message);
          } else if (frame.type === 'metadata') {
            setCost((prev) => prev + (frame.cost || 0));
          }
        }
      );
      
      if (accumulatedText) {
        setMessages((prev) => [...prev, { role: 'assistant', content: accumulatedText }]);
      }
    } catch (e: any) {
      setError(e.message || 'Stream connection failed');
    } finally {
      setSending(false);
      setStreamingProgress('');
      setStreamingText('');
      setStreamingArtifacts([]);
    }
  };

  const handleClear = () => {
    setMessages([]);
    setCost(0);
    setError(null);
    setStreamingText('');
    setStreamingProgress('');
    setStreamingArtifacts([]);
  };

  if (!hasConfig) {
    return (
      <div className="container" style={{ maxWidth: '650px' }}>
        <div className="alert alert-warning shadow-sm rounded-4 p-4 text-center mt-5">
          <span style={{ fontSize: '3rem' }}>⚠️</span>
          <h4 className="fw-bold mt-3">Configuration Incomplete</h4>
          <p className="text-secondary small">
            Please configure your AI Provider and API keys before opening the Chat Workbench.
          </p>
          <Link className="btn btn-primary mt-2" to="/setup">
            Configure Setup
          </Link>
        </div>
      </div>
    );
  }

  const SUGGESTED_PROMPTS = [
    { text: 'Calculate 15% of 240', label: '🧮 Math: 15% of 240' },
    { text: 'Greet me in pirate style, my name is Sam', label: '🏴‍☠️ Pirate Greeting' },
    { text: 'What is (1024 / 8) + 7 and then say hi casually', label: '🤖 Math + Greeting' },
  ];

  return (
    <div className="container animate-fade-in" style={{ maxWidth: '850px' }}>
      <div className="d-flex justify-content-between align-items-center mb-3">
        <div>
          <h4 className="fw-bold mb-0">💬 Chat Workbench</h4>
          <small className="text-muted">
            Using {config.provider} ({config.model})
          </small>
        </div>
        <button className="btn btn-outline-danger btn-sm" onClick={handleClear} disabled={messages.length === 0 && !sending}>
          Clear History
        </button>
      </div>

      {error && (
        <div className="alert alert-danger alert-dismissible fade show shadow-sm mb-3" role="alert">
          <strong>Error:</strong> {error}
          <button type="button" className="btn-close" onClick={() => setError(null)}></button>
        </div>
      )}

      <ChatWindow
        messages={messages}
        streamingText={streamingText}
        streamingProgress={streamingProgress}
        streamingArtifacts={streamingArtifacts}
        cost={cost}
      />

      {messages.length === 0 && !sending && (
        <div className="mb-4">
          <div className="small fw-semibold text-muted mb-2">Example Prompts:</div>
          <div className="d-flex flex-wrap gap-2">
            {SUGGESTED_PROMPTS.map((p, idx) => (
              <button
                key={idx}
                type="button"
                className="btn btn-sm btn-outline-primary bg-white text-dark border-light shadow-sm"
                onClick={() => handleSend(p.text)}
              >
                {p.label}
              </button>
            ))}
          </div>
        </div>
      )}

      <form
        onSubmit={(e) => {
          e.preventDefault();
          handleSend();
        }}
      >
        <div className="input-group shadow-sm rounded-3 overflow-hidden">
          <input
            type="text"
            className="form-control py-3"
            placeholder="Type your question here (e.g. Calculate 2 * 3.14159 * 10)..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={sending}
          />
          <button className="btn btn-primary px-4" type="submit" disabled={sending || !input.trim()}>
            {sending ? 'Streaming...' : 'Send'}
          </button>
        </div>
      </form>
    </div>
  );
};

export default ChatPage;
