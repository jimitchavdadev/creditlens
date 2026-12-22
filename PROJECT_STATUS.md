# Project Status — CreditLens
- **Current Phase**: Audit & Remediation Completed (`audit/remediation`)
- **Last Updated**: 2026-12-22

## Completed Functionality
- **Auth & RBAC**: JWT (`HS256`) authentication with per-user salted `pbkdf2_hmac` password hashing, rate-limited `/api/v1/auth/login`, and `ANALYST` / `UNDERWRITER` / `ADMIN` role enforcement.
- **ML & Explainability**: Calibrated 800-row synthetic credit dataset with 75/25 train/test split (`LogisticRegression` + `StandardScaler`, held-out test ROC-AUC `0.7473`) and exact linear Shapley attributions in log-odds space.
- **Database Integrity**: PostgreSQL 16 schema with `ForeignKey` constraints, `CheckConstraint`s, `JSONB` explanations, indexes on `created_at` and `application_id`, race-safe `ON CONFLICT DO NOTHING` seeding, and `with_for_update()` override locking.
- **Fairness & Audit Trail**: SQL-aggregated `/api/v1/fairness` with 4/5ths disparate-impact ratio, paginated `/api/v1/applications`, and `GET /api/v1/applications/{app_id}/logs`.
- **Frontend**: Modular React 19 + TypeScript UI (`VITE_API_URL`, Login UI, cohort selector, model registry badge, audit log viewer, responsive layout, accessible labels).

## Verified Tests
- Backend Pytest (`backend/tests/`): **8 passed, 0 failed** (94% statement coverage) against live PostgreSQL 16.
- Frontend TypeScript & Vite build (`tsc --noEmit && vite build`): **passed**.
- Playwright Headless Chromium E2E: **passed** across desktop (`1280x800`), tablet (`768x1024`), and mobile (`375x812`) with zero page errors and zero unexpected console errors.
