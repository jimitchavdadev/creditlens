import { ApplicationDetail } from './components/ApplicationDetail';
import { FairnessBar } from './components/FairnessBar';
import { IntakeForm } from './components/IntakeForm';
import { LoginView } from './components/LoginView';
import { useCreditLens } from './hooks/useCreditLens';

export function App() {
  const {
    token,
    user,
    authError,
    authLoading,
    apps,
    fairness,
    models,
    selected,
    setSelected,
    logs,
    statusMsg,
    errorMsg,
    submitting,
    overriding,
    handleLogin,
    handleLogout,
    handleSubmitApp,
    handleOverride,
  } = useCreditLens();

  if (!token || !user) {
    return <LoginView onLogin={handleLogin} error={authError} loading={authLoading} />;
  }

  const activeModel = models.find((m) => m.status === 'ACTIVE') ?? models[0] ?? null;

  return (
    <div className="cl-container">
      <header className="cl-header">
        <div>
          <h1 style={{ margin: 0, fontSize: 22 }}>CreditLens · Explainable Credit Assessment</h1>
          <p style={{ margin: '4px 0 0', color: '#475569', fontSize: 13 }}>
            Shapley Feature Attributions · Risk Bands · Fairness Parity · Underwriter Override
          </p>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10, flexWrap: 'wrap' }}>
          {statusMsg && (
            <span role="status" style={{ background: '#ccfbf1', color: '#115e59', padding: '6px 12px', borderRadius: 999, fontSize: 12, fontWeight: 700 }}>
              {statusMsg}
            </span>
          )}
          <span style={{ fontSize: 12, color: '#334155' }}>
            {user.email} (<strong>{user.role}</strong>)
          </span>
          <button
            type="button"
            onClick={handleLogout}
            style={{ padding: '6px 10px', borderRadius: 6, border: '1px solid #cbd5e1', background: '#fff', cursor: 'pointer', fontSize: 12 }}
          >
            Sign Out
          </button>
        </div>
      </header>

      {errorMsg && (
        <div role="alert" style={{ background: '#ffe4e6', color: '#9f1239', padding: '10px 14px', borderRadius: 8, marginBottom: 14, fontSize: 13 }}>
          {errorMsg}
        </div>
      )}

      <FairnessBar fairness={fairness} activeModel={activeModel} />

      <div className="cl-main-grid">
        <IntakeForm onSubmit={handleSubmitApp} submitting={submitting} />

        <section className="cl-card">
          <h2 style={{ marginTop: 0, fontSize: 16 }}>
            Applications &amp; Feature Explanations ({apps.length})
          </h2>
          {apps.length === 0 ? (
            <p style={{ fontSize: 13, color: '#64748b' }}>No applications found. Submit one to get started.</p>
          ) : (
            apps.map((a) => (
              <button
                key={a.id}
                type="button"
                className="cl-app-btn"
                data-selected={selected?.id === a.id}
                onClick={() => setSelected(a)}
              >
                <strong>{a.applicant_name} ({a.applicant_group})</strong>
                <span style={{ fontWeight: 700 }}>
                  {a.risk_band} · {(a.default_probability * 100).toFixed(1)}% · {a.decision}
                </span>
              </button>
            ))
          )}

          {selected && (
            <ApplicationDetail
              selected={selected}
              logs={logs}
              userRole={user.role}
              overriding={overriding}
              onOverride={handleOverride}
            />
          )}
        </section>
      </div>
    </div>
  );
}
