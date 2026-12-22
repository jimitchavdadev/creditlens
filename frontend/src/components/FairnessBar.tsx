import type { FairnessResponse, ModelVersion } from '../types';

interface Props {
  fairness: FairnessResponse;
  activeModel: ModelVersion | null;
}

export function FairnessBar({ fairness, activeModel }: Props) {
  const ratio = fairness.disparate_impact_ratio;
  const pass = fairness.four_fifths_pass;

  return (
    <section className="cl-fairness-grid" aria-label="Fairness and Model Registry">
      {fairness.cohorts.map((f) => (
        <div key={f.group} className="cl-card">
          <div style={{ fontSize: 11, color: '#64748b', fontWeight: 700 }}>
            FAIRNESS COHORT: {f.group}
          </div>
          <div style={{ fontSize: 18, fontWeight: 700, marginTop: 4 }}>
            {f.approval_rate_pct}% Approved ({f.approved_count}/{f.decided_count} decided · {f.count} total)
          </div>
          <div style={{ fontSize: 12, color: '#475569', marginTop: 2 }}>
            Mean Default Prob: {(f.mean_default_prob * 100).toFixed(1)}%
          </div>
        </div>
      ))}

      <div className="cl-card">
        <div style={{ fontSize: 11, color: '#64748b', fontWeight: 700 }}>
          4/5THS PARITY RATIO
        </div>
        <div style={{ fontSize: 18, fontWeight: 700, marginTop: 4 }}>
          {ratio !== null ? ratio.toFixed(2) : 'N/A'}{' '}
          {pass !== null && (
            <span
              style={{
                fontSize: 12,
                padding: '2px 8px',
                borderRadius: 999,
                background: pass ? '#ccfbf1' : '#ffe4e6',
                color: pass ? '#115e59' : '#9f1239',
              }}
            >
              {pass ? 'PASS (>= 0.80)' : 'ALERT (< 0.80)'}
            </span>
          )}
        </div>
        <div style={{ fontSize: 12, color: '#475569', marginTop: 2 }}>
          {activeModel
            ? `Model: ${activeModel.id} · AUC ${activeModel.auc_score} (n=${activeModel.dataset_size})`
            : 'Model: Loading...'}
        </div>
      </div>
    </section>
  );
}
