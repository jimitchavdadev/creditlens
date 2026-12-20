import { useEffect, useState } from 'react';

interface Explanation {
  feature: string;
  value: number;
  shap_impact: number;
}

interface Application {
  id: string;
  applicant_name: string;
  applicant_group: string;
  default_probability: number;
  risk_band: string;
  decision: string;
  explanations: Explanation[];
}

interface FairnessRow {
  group: string;
  count: number;
  approval_rate_pct: number;
  mean_default_prob: number;
}

const API = 'http://127.0.0.1:14205/api/v1';

export function App() {
  const [apps, setApps] = useState<Application[]>([]);
  const [fairness, setFairness] = useState<FairnessRow[]>([]);
  const [selected, setSelected] = useState<Application | null>(null);
  const [rationale, setRationale] = useState('');
  const [statusMsg, setStatusMsg] = useState('');

  const [name, setName] = useState('');
  const [income, setIncome] = useState(65000);
  const [dti, setDti] = useState(0.32);
  const [historyMonths, setHistoryMonths] = useState(48);
  const [missed, setMissed] = useState(1);
  const [util, setUtil] = useState(42);
  const [loan, setLoan] = useState(20000);

  async function refresh() {
    const [a, f] = await Promise.all([
      fetch(`${API}/applications`).then((r) => r.json()),
      fetch(`${API}/fairness`).then((r) => r.json()),
    ]);
    setApps(a);
    setFairness(f);
    if (!selected && a.length > 0) setSelected(a[0]);
  }

  useEffect(() => {
    void refresh();
  }, []);

  async function submitApp(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch(`${API}/applications`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        applicant_name: name,
        applicant_group: 'GROUP_A',
        annual_income: Number(income),
        debt_to_income: Number(dti),
        credit_history_months: Number(historyMonths),
        missed_payments: Number(missed),
        utilization_pct: Number(util),
        loan_amount: Number(loan),
      }),
    });
    const created = await res.json();
    setStatusMsg(`Assessed ${created.applicant_name}: ${created.risk_band}`);
    setName('');
    setSelected(created);
    await refresh();
  }

  async function overrideDecision(decision: 'APPROVED' | 'DECLINED') {
    if (!selected || !rationale.trim()) return;
    await fetch(`${API}/applications/${selected.id}/override`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ decision, rationale }),
    });
    setStatusMsg(`Overridden to ${decision}`);
    setRationale('');
    await refresh();
  }

  return (
    <div style={{ maxWidth: 1180, margin: '0 auto', padding: 24 }}>
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
        <div>
          <h1 style={{ margin: 0, fontSize: 24 }}>CreditLens · Explainable Credit Assessment</h1>
          <p style={{ margin: '4px 0 0', color: '#475569', fontSize: 13 }}>
            Shapley Feature Attributions · Risk Bands · Fairness Parity · Underwriter Override
          </p>
        </div>
        {statusMsg && <span style={{ background: '#ccfbf1', color: '#115e59', padding: '6px 12px', borderRadius: 999, fontSize: 12, fontWeight: 700 }}>{statusMsg}</span>}
      </header>

      <section style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit,minmax(220px,1fr))', gap: 12, marginBottom: 18 }}>
        {fairness.map((f) => (
          <div key={f.group} style={{ background: '#fff', border: '1px solid #e2e8f0', borderRadius: 10, padding: 12 }}>
            <div style={{ fontSize: 11, color: '#64748b' }}>FAIRNESS COHORT: {f.group}</div>
            <div style={{ fontSize: 18, fontWeight: 700 }}>{f.approval_rate_pct}% Approved ({f.count})</div>
            <div style={{ fontSize: 12, color: '#475569' }}>Mean Default Prob: {(f.mean_default_prob * 100).toFixed(1)}%</div>
          </div>
        ))}
      </section>

      <div style={{ display: 'grid', gridTemplateColumns: '340px 1fr', gap: 16, alignItems: 'start' }}>
        <section style={{ background: '#fff', border: '1px solid #e2e8f0', borderRadius: 12, padding: 16 }}>
          <h2 style={{ marginTop: 0, fontSize: 16 }}>Assess Applicant</h2>
          <form onSubmit={submitApp} style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            <input required value={name} onChange={(e) => setName(e.target.value)} placeholder="Applicant name" style={{ padding: 8 }} />
            <input type="number" value={income} onChange={(e) => setIncome(Number(e.target.value))} placeholder="Annual income" style={{ padding: 8 }} />
            <input type="number" step="0.01" value={dti} onChange={(e) => setDti(Number(e.target.value))} placeholder="Debt-to-income" style={{ padding: 8 }} />
            <input type="number" value={historyMonths} onChange={(e) => setHistoryMonths(Number(e.target.value))} placeholder="History months" style={{ padding: 8 }} />
            <input type="number" value={missed} onChange={(e) => setMissed(Number(e.target.value))} placeholder="Missed payments" style={{ padding: 8 }} />
            <input type="number" value={util} onChange={(e) => setUtil(Number(e.target.value))} placeholder="Utilization %" style={{ padding: 8 }} />
            <input type="number" value={loan} onChange={(e) => setLoan(Number(e.target.value))} placeholder="Loan amount" style={{ padding: 8 }} />
            <button type="submit" style={{ background: '#0f766e', color: '#fff', border: 'none', borderRadius: 8, padding: 10, fontWeight: 700, cursor: 'pointer' }}>
              Score &amp; Explain
            </button>
          </form>
        </section>

        <section style={{ background: '#fff', border: '1px solid #e2e8f0', borderRadius: 12, padding: 16 }}>
          <h2 style={{ marginTop: 0, fontSize: 16 }}>Applications &amp; Feature Explanations ({apps.length})</h2>
          {apps.map((a) => (
            <div key={a.id} onClick={() => setSelected(a)} style={{ padding: 10, borderBottom: '1px solid #f1f5f9', cursor: 'pointer', background: selected?.id === a.id ? '#f0fdfa' : 'transparent' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <strong>{a.applicant_name} ({a.applicant_group})</strong>
                <span style={{ fontWeight: 700 }}>{a.risk_band} · {(a.default_probability * 100).toFixed(1)}% · {a.decision}</span>
              </div>
            </div>
          ))}

          {selected && (
            <div style={{ marginTop: 14, paddingTop: 14, borderTop: '1px solid #e2e8f0' }}>
              <h3 style={{ margin: '0 0 8px', fontSize: 14 }}>SHAP Feature Contributions — {selected.applicant_name}</h3>
              {selected.explanations.map((ex) => (
                <div key={ex.feature} style={{ display: 'flex', justifyContent: 'space-between', fontSize: 12, padding: '4px 0' }}>
                  <span>{ex.feature} (= {ex.value})</span>
                  <strong style={{ color: ex.shap_impact > 0 ? '#be123c' : '#0f766e' }}>
                    {ex.shap_impact > 0 ? '+' : ''}{ex.shap_impact}
                  </strong>
                </div>
              ))}
              <div style={{ display: 'flex', gap: 8, marginTop: 12 }}>
                <input value={rationale} onChange={(e) => setRationale(e.target.value)} placeholder="Mandatory override rationale" style={{ flex: 1, padding: 8 }} />
                <button type="button" onClick={() => overrideDecision('APPROVED')} style={{ background: '#0f766e', color: '#fff', border: 'none', borderRadius: 6, padding: '8px 12px', cursor: 'pointer' }}>Approve</button>
                <button type="button" onClick={() => overrideDecision('DECLINED')} style={{ background: '#be123c', color: '#fff', border: 'none', borderRadius: 6, padding: '8px 12px', cursor: 'pointer' }}>Decline</button>
              </div>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
