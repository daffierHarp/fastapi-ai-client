import React from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import ToolCallBadge from './ToolCallBadge';
import { ToolChatMessage } from '../types';

interface ChatWindowProps {
  messages: ToolChatMessage[];
  streamingText?: string;
  streamingProgress?: string;
  streamingArtifacts?: { tool: string; data: any }[];
  cost?: number;
}

export const ChatWindow: React.FC<ChatWindowProps> = ({
  messages,
  streamingText,
  streamingProgress,
  streamingArtifacts = [],
  cost,
}) => {
  return (
    <div className="card shadow-sm mb-3">
      <div className="card-header bg-white py-3 border-0 d-flex justify-content-between align-items-center">
        <h5 className="mb-0 fw-bold">Chat Session</h5>
        {cost !== undefined && cost > 0 && (
          <span className="badge bg-secondary">Session Cost: ${cost.toFixed(6)}</span>
        )}
      </div>
      <div className="card-body bg-light border-top border-bottom" style={{ height: '480px', overflowY: 'auto' }}>
        <div className="d-flex flex-column gap-3">
          {messages.length === 0 && !streamingText && !streamingProgress && (
            <div className="text-center text-muted py-5">
              <span style={{ fontSize: '3rem' }}>💬</span>
              <h5 className="mt-3">No messages yet</h5>
              <p className="small text-secondary">Ask a question or try one of the suggestions below to start chatting!</p>
            </div>
          )}

          {messages.map((msg, idx) => {
            if (msg.role === 'system' || msg.role === 'tool') return null;

            const isUser = msg.role === 'user';
            return (
              <div key={idx} className={`d-flex ${isUser ? 'justify-content-end' : 'justify-content-start'}`}>
                <div
                  className={`p-3 rounded shadow-sm`}
                  style={{
                    maxWidth: '80%',
                    backgroundColor: isUser ? '#0d6efd' : '#ffffff',
                    color: isUser ? '#ffffff' : '#212529',
                  }}
                >
                  <div className="small fw-semibold mb-1" style={{ opacity: 0.8 }}>
                    {isUser ? 'You' : 'Assistant'}
                  </div>
                  <div>
                    {isUser ? (
                      msg.content
                    ) : (
                      <ReactMarkdown remarkPlugins={[remarkGfm]}>{msg.content}</ReactMarkdown>
                    )}
                  </div>
                </div>
              </div>
            );
          })}

          {(streamingProgress || streamingText || streamingArtifacts.length > 0) && (
            <div className="d-flex justify-content-start">
              <div className="p-3 rounded shadow-sm bg-white" style={{ maxWidth: '80%', color: '#212529' }}>
                <div className="small fw-semibold mb-1 text-muted">Assistant</div>
                
                {streamingArtifacts.map((art, idx) => (
                  <ToolCallBadge key={idx} tool={art.tool} data={art.data} />
                ))}

                {streamingProgress && (
                  <div className="d-flex align-items-center gap-2 text-primary small my-2">
                    <span className="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span>
                    <span>{streamingProgress}</span>
                  </div>
                )}

                {streamingText && (
                  <div>
                    <ReactMarkdown remarkPlugins={[remarkGfm]}>{streamingText}</ReactMarkdown>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default ChatWindow;
