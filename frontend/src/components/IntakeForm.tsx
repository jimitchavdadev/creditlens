import { useState } from 'react';

interface IntakePayload {
  applicant_name: string;
  applicant_group: 'GROUP_A' | 'GROUP_B' | 'GROUP_C';
  annual_income: number;
  debt_to_income: number;
  credit_history_months: number;
  missed_payments: number;
  utilization_pct: number;
  loan_amount: number;
}

interface Props {
  onSubmit: (payload: IntakePayload) => Promise<void>;
  submitting: boolean;
}

export function IntakeForm({ onSubmit, submitting }: Props) {
  const [name, setName] = useState('');
  const [group, setGroup] = useState<'GROUP_A' | 'GROUP_B' | 'GROUP_C'>('GROUP_A');
  const [income, setIncome] = useState('65000');
  const [dti, setDti] = useState('0.32');
  const [historyMonths, setHistoryMonths] = useState('48');
  const [missed, setMissed] = useState('1');
  const [util, setUtil] = useState('42');
  const [loan, setLoan] = useState('20000');

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    await onSubmit({
      applicant_name: name,
      applicant_group: group,
      annual_income: Number(income),
      debt_to_income: Number(dti),
      credit_history_months: Number(historyMonths),
      missed_payments: Number(missed),
      utilization_pct: Number(util),
      loan_amount: Number(loan),
    });
    setName('');
  }

  return (
    <section className="cl-card">
      <h2 style={{ marginTop: 0, fontSize: 16 }}>Assess Applicant</h2>
      <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
        <label className="cl-field" htmlFor="app-name">
          Applicant Name
          <input id="app-name" className="cl-input" required value={name} onChange={(e) => setName(e.target.value)} placeholder="e.g. Jordan Rivera" />
        </label>

        <label className="cl-field" htmlFor="app-group">
          Fairness Cohort
          <select id="app-group" className="cl-input" value={group} onChange={(e) => setGroup(e.target.value as 'GROUP_A' | 'GROUP_B' | 'GROUP_C')}>
            <option value="GROUP_A">GROUP_A</option>
            <option value="GROUP_B">GROUP_B</option>
            <option value="GROUP_C">GROUP_C</option>
          </select>
        </label>

        <label className="cl-field" htmlFor="app-income">
          Annual Income ($)
          <input id="app-income" className="cl-input" type="number" step="any" value={income} onChange={(e) => setIncome(e.target.value)} />
        </label>

        <label className="cl-field" htmlFor="app-dti">
          Debt-to-Income Ratio (0.0 – 1.5)
          <input id="app-dti" className="cl-input" type="number" step="0.01" value={dti} onChange={(e) => setDti(e.target.value)} />
        </label>

        <label className="cl-field" htmlFor="app-history">
          Credit History (Months)
          <input id="app-history" className="cl-input" type="number" value={historyMonths} onChange={(e) => setHistoryMonths(e.target.value)} />
        </label>

        <label className="cl-field" htmlFor="app-missed">
          Missed Payments
          <input id="app-missed" className="cl-input" type="number" value={missed} onChange={(e) => setMissed(e.target.value)} />
        </label>

        <label className="cl-field" htmlFor="app-util">
          Credit Utilization (%)
          <input id="app-util" className="cl-input" type="number" step="0.1" value={util} onChange={(e) => setUtil(e.target.value)} />
        </label>

        <label className="cl-field" htmlFor="app-loan">
          Loan Amount ($)
          <input id="app-loan" className="cl-input" type="number" step="any" value={loan} onChange={(e) => setLoan(e.target.value)} />
        </label>

        <button
          type="submit"
          disabled={submitting}
          style={{
            background: '#0f766e',
            color: '#fff',
            border: 'none',
            borderRadius: 8,
            padding: 10,
            fontWeight: 700,
            cursor: submitting ? 'not-allowed' : 'pointer',
            opacity: submitting ? 0.7 : 1,
          }}
        >
          {submitting ? 'Scoring...' : 'Score & Explain'}
        </button>
      </form>
    </section>
  );
}
