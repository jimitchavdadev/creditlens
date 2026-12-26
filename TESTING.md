# Testing — CreditLens

## Backend Pytest (`backend/tests/`)
- `tests/test_auth_and_security.py`: Verifies `/api/v1/health` (200 OK & 503 degraded), unauthenticated access blocking (`401`), login & RBAC enforcement (`403` for Analyst override), login rate limiting (`429`), and strict CORS origin rejection.
- `tests/test_credit_and_fairness.py`: Verifies strict validation (`-100` income, whitespace name, invalid cohort, `Infinity` float -> `422`), calibrated model registry (`clf-logreg-v2`), 6-feature SHAP scoring, override concurrency/no-op (`409`), audit log persistence (`GET /applications/{id}/logs`), pagination, and fairness 4/5ths disparate-impact ratio.

Run against PostgreSQL 16:
```bash
cd backend
DATABASE_URL=postgresql+psycopg://creditlens:creditlens_audit_pass@127.0.0.1:25105/creditlens .venv/bin/pytest -v --cov=app --cov-report=term-missing
```

## Frontend Build & Playwright E2E
- Typecheck & build: `cd frontend && ./node_modules/.bin/tsc --noEmit && npm run build`
- Playwright headless Chromium E2E verified login/RBAC, 422 error banner handling, `GROUP_A`/`GROUP_B` scoring, SHAP + model badge, rationale validation, override + reload persistence, logout, and responsive viewports (`1280x800`, `768x1024`, `375x812`).
