import { useState } from 'react';
import type { Application, DecisionLog, UserRole } from '../types';

interface Props {
  selected: Application;
  logs: DecisionLog[];
  userRole: UserRole;
  overriding: boolean;
  onOverride: (decision: 'APPROVED' | 'DECLINED', rationale: string) => Promise<void>;
}

export function ApplicationDetail({ selected, logs, userRole, overriding, onOverride }: Props) {
  const [rationale, setRationale] = useState('');
  const [localError, setLocalError] = useState('');

  const canOverride = userRole === 'UNDERWRITER' || userRole === 'ADMIN';

  async function handleOverride(decision: 'APPROVED' | 'DECLINED') {
    if (rationale.trim().length < 3) {
      setLocalError('Override rationale must be at least 3 characters.');
      return;
    }
    setLocalError('');
    await onOverride(decision, rationale.trim());
    setRationale('');
  }

  return (
    <div style={{ marginTop: 14, paddingTop: 14, borderTop: '1px solid #e2e8f0' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: 8, marginBottom: 8 }}>
        <h3 style={{ margin: 0, fontSize: 15 }}>
          SHAP Feature Contributions — {selected.applicant_name}
        </h3>
        <span style={{ fontSize: 12, color: '#475569' }}>
          Model: <code>{selected.model_version_id}</code> · Decision: <strong>{selected.decision}</strong>
        </span>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: 6, fontSize: 12, color: '#475569', marginBottom: 10, background: '#f8fafc', padding: 8, borderRadius: 8 }}>
        <div>Income: ${selected.annual_income.toLocaleString()}</div>
        <div>DTI: {selected.debt_to_income}</div>
        <div>History: {selected.credit_history_months}m</div>
        <div>Missed: {selected.missed_payments}</div>
        <div>Util: {selected.utilization_pct}%</div>
        <div>Loan: ${selected.loan_amount.toLocaleString()}</div>
      </div>

      {selected.explanations.map((ex) => (
        <div key={ex.feature} style={{ display: 'flex', justifyContent: 'space-between', fontSize: 12, padding: '4px 0' }}>
          <span>{ex.feature} (= {ex.value})</span>
          <strong style={{ color: ex.shap_impact > 0 ? '#be123c' : '#0f766e' }}>
            {ex.shap_impact > 0 ? '+' : ''}{ex.shap_impact}
          </strong>
        </div>
      ))}

      {canOverride ? (
        <div style={{ marginTop: 12 }}>
          <label className="cl-field" htmlFor="override-rationale">
            Underwriter Override Rationale (Required)
          </label>
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginTop: 4 }}>
            <input
              id="override-rationale"
              className="cl-input"
              style={{ flex: '1 1 220px' }}
              value={rationale}
              onChange={(e) => setRationale(e.target.value)}
              placeholder="Mandatory override rationale (min 3 chars)"
            />
            <button
              type="button"
              disabled={overriding || selected.decision === 'APPROVED'}
              onClick={() => handleOverride('APPROVED')}
              style={{ background: '#0f766e', color: '#fff', border: 'none', borderRadius: 6, padding: '8px 12px', cursor: 'pointer', opacity: overriding || selected.decision === 'APPROVED' ? 0.6 : 1 }}
            >
              Approve
            </button>
            <button
              type="button"
              disabled={overriding || selected.decision === 'DECLINED'}
              onClick={() => handleOverride('DECLINED')}
              style={{ background: '#be123c', color: '#fff', border: 'none', borderRadius: 6, padding: '8px 12px', cursor: 'pointer', opacity: overriding || selected.decision === 'DECLINED' ? 0.6 : 1 }}
            >
              Decline
            </button>
          </div>
          {localError && (
            <div role="alert" style={{ color: '#9f1239', fontSize: 12, marginTop: 6 }}>
              {localError}
            </div>
          )}
        </div>
      ) : (
        <p style={{ fontSize: 12, color: '#64748b', marginTop: 12 }}>
          Read-only decision view: Underwriter or Admin role required to override.
        </p>
      )}

      <div style={{ marginTop: 14, paddingTop: 10, borderTop: '1px solid #f1f5f9' }}>
        <h4 style={{ margin: '0 0 6px', fontSize: 13 }}>Decision Audit Log ({logs.length})</h4>
        {logs.length === 0 ? (
          <div style={{ fontSize: 12, color: '#64748b' }}>No manual overrides recorded yet.</div>
        ) : (
          logs.map((log) => (
            <div key={log.id} style={{ fontSize: 12, padding: '6px 8px', background: '#f8fafc', borderRadius: 6, marginBottom: 6 }}>
              <div>
                <strong>{log.previous_decision}</strong> → <strong>{log.new_decision}</strong> by <code>{log.actor}</code>
              </div>
              <div style={{ color: '#334155', marginTop: 2 }}>{log.rationale}</div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
