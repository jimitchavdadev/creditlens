# Feature Verification Matrix — CreditLens

| Feature | UI | Backend | Database | Tests | Final Status |
|---|---|---|---|---|---|
| **Healthcheck (`/api/v1/health`)** | N/A | `SELECT 1`, returns 200 or structured 503 | `SessionLocal` | `test_health_ok`, `test_health_degraded_returns_503` | **Verified** |
| **JWT Auth & RBAC** | `LoginView.tsx`, Sign Out, role badge | `auth.py`, `routes_auth.py`, rate-limited `/auth/login` | `users` table + `CheckConstraint` | `test_unauthenticated_access_blocked`, `test_login_and_rbac_enforcement`, `test_login_rate_limiting` | **Verified** |
| **Feature Validation** | `<label>`s, `role="alert"` error banner | `schemas.py` (`allow_inf_nan=False`, bounds) + `main.py` 422 handler | `CheckConstraint`s on `credit_applications` | `test_input_validation_rejects_bad_payloads` + Playwright `-100` test | **Verified** |
| **Credit Scoring & Linear SHAP** | `IntakeForm.tsx` + `ApplicationDetail.tsx` | `scoring.py` (800-row calibrated dataset, 75/25 split, `roc_auc_score=0.7473`) | `credit_applications` (`JSONB` explanations) | `test_scoring_models_override_audit_log_and_fairness` + Playwright | **Verified** |
| **Model Registry Tracking** | `FairnessBar.tsx` displays active model ID & AUC | `GET /api/v1/models` + active model lookup on `POST /applications` | `credit_model_versions` + `ForeignKey` | `test_scoring_models_override_audit_log_and_fairness` + Playwright | **Verified** |
| **Cohort Fairness Monitoring** | Cohort `<select>` + `FairnessBar.tsx` 4/5ths ratio | `routes_fairness.py` SQL aggregation + `disparate_impact_ratio` | `credit_applications` | `test_scoring_models_override_audit_log_and_fairness` + Playwright | **Verified** |
| **Human Override & Audit Log** | Rationale validation, Approve/Decline, Audit Log list | `with_for_update()`, `409` no-op guard, JWT `actor`, `GET /applications/{id}/logs` | `credit_decision_logs` + `ForeignKey` | `test_scoring_models_override_audit_log_and_fairness` + Playwright reload test | **Verified** |
