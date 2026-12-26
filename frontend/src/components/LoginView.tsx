import { useState } from 'react';

interface Props {
  onLogin: (email: string, password: string) => Promise<void>;
  error: string;
  loading: boolean;
}

export function LoginView({ onLogin, error, loading }: Props) {
  const [email, setEmail] = useState('underwriter@creditlens.local');
  const [password, setPassword] = useState('Underwriter123!');

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    await onLogin(email, password);
  }

  return (
    <div className="cl-container" style={{ maxWidth: 440, paddingTop: 64 }}>
      <div className="cl-card">
        <h1 style={{ margin: '0 0 6px', fontSize: 22 }}>CreditLens Sign In</h1>
        <p style={{ margin: '0 0 16px', color: '#475569', fontSize: 13 }}>
          Authenticate to access credit scoring, SHAP explanations, fairness parity, and audit logs.
        </p>

        {error && (
          <div
            role="alert"
            style={{
              background: '#ffe4e6',
              color: '#9f1239',
              padding: '8px 12px',
              borderRadius: 8,
              fontSize: 13,
              marginBottom: 12,
            }}
          >
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
          <label className="cl-field" htmlFor="login-email">
            Email
            <input
              id="login-email"
              className="cl-input"
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </label>
          <label className="cl-field" htmlFor="login-password">
            Password
            <input
              id="login-password"
              className="cl-input"
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </label>
          <button
            type="submit"
            disabled={loading}
            style={{
              background: '#0f766e',
              color: '#fff',
              border: 'none',
              borderRadius: 8,
              padding: 10,
              fontWeight: 700,
              cursor: loading ? 'not-allowed' : 'pointer',
              opacity: loading ? 0.7 : 1,
            }}
          >
            {loading ? 'Signing in...' : 'Sign In'}
          </button>
        </form>

        <div style={{ marginTop: 14, display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          <button
            type="button"
            onClick={() => {
              setEmail('underwriter@creditlens.local');
              setPassword('Underwriter123!');
            }}
            style={{ fontSize: 12, padding: '6px 10px', borderRadius: 6, border: '1px solid #cbd5e1', background: '#f8fafc', cursor: 'pointer' }}
          >
            Fill Underwriter
          </button>
          <button
            type="button"
            onClick={() => {
              setEmail('analyst@creditlens.local');
              setPassword('Analyst123!');
            }}
            style={{ fontSize: 12, padding: '6px 10px', borderRadius: 6, border: '1px solid #cbd5e1', background: '#f8fafc', cursor: 'pointer' }}
          >
            Fill Analyst
          </button>
        </div>
      </div>
    </div>
  );
}
