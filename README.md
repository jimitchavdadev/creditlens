# CreditLens: Explainable Credit Assessment

CreditLens provides authenticated, reviewable credit-risk assessment with strict Pydantic/DB validation, model registry tracking, risk banding, linear Shapley feature attributions, cohort fairness parity monitoring (4/5ths disparate-impact ratio), and RBAC-enforced human overrides with full audit logs.

## Technology Stack
- **Frontend**: React 19, Vite 6, TypeScript
- **Backend**: FastAPI, Python 3.14, scikit-learn, Pandas, PyJWT, PostgreSQL 16 (`15605`), Pytest

## Quick Start
```bash
cp .env.example .env
docker compose -f docker-compose.yml -f docker-compose.host.yml up -d postgres

cd backend && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn app.main:app --port 14205

cd ../frontend && npm install && npm run dev   # http://127.0.0.1:13205
```

## Demo Credentials (when `SEED_DEMO_ON_START=true`)
- **Underwriter** (score + override): `underwriter@creditlens.local` / `Underwriter123!`
- **Analyst** (score + read-only): `analyst@creditlens.local` / `Analyst123!`
- **Admin** (full access): `admin@creditlens.local` / `Admin123!`
