import React from 'react';

interface ToolCallBadgeProps {
  tool: string;
  data: any;
}

export const ToolCallBadge: React.FC<ToolCallBadgeProps> = ({ tool, data }) => {
  const isCalc = tool === 'calculator' || data?.artifact_type === 'calculator_result';
  const isGreet = tool === 'random_greeting' || data?.artifact_type === 'greeting_result';

  return (
    <div className="card shadow-sm my-2" style={{ maxWidth: '450px', borderLeft: '4px solid #0d6efd' }}>
      <div className="card-header bg-white py-2 border-0 d-flex align-items-center gap-2">
        <span style={{ fontSize: '1.1rem' }}>{isCalc ? '🧮' : isGreet ? '👋' : '⚙️'}</span>
        <strong className="text-capitalize mb-0" style={{ fontSize: '0.88rem' }}>
          {tool === 'calculator' ? 'Calculator' : tool === 'random_greeting' ? 'Greeting Generator' : tool} Tool
        </strong>
      </div>
      <div className="card-body py-2 bg-light border-top">
        {isCalc && data?.success && (
          <div>
            <div className="text-muted" style={{ fontSize: '0.75rem', fontWeight: 600 }}>EXPRESSION</div>
            <code className="d-block mb-2 p-2 bg-white rounded border border-light" style={{ fontSize: '0.85rem', color: '#0d6efd' }}>{data.expression}</code>
            <div className="text-muted" style={{ fontSize: '0.75rem', fontWeight: 600 }}>RESULT</div>
            <div className="fw-bold fs-5 text-success" style={{ letterSpacing: '0.5px' }}>{data.result}</div>
          </div>
        )}
        {isGreet && data?.success && (
          <div>
            <div className="text-muted" style={{ fontSize: '0.75rem', fontWeight: 600 }}>
              GREETING ({String(data.style || '').toUpperCase()})
            </div>
            <p className="mb-0 fw-semibold text-primary" style={{ fontSize: '0.92rem', fontStyle: 'italic' }}>
              "{data.greeting}"
            </p>
          </div>
        )}
        {data?.success === false && (
          <div className="text-danger small py-1">
            <strong>Error:</strong> {data.error || 'Execution failed'}
          </div>
        )}
      </div>
    </div>
  );
};

export default ToolCallBadge;
