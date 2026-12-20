# Development and Setup — CreditLens: Explainable Credit Assessment (F05)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Environment Variables (`.env.example`)
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `POSTGRES_DB`
- `DATABASE_URL`
- `API_PORT`
- `VITE_API_URL`

## 2. Setup Instructions (from `README.md`)
# CreditLens: Explainable Credit Assessment

CreditLens provides transparent, reviewable credit-risk assessment with feature validation, model registry tracking, risk banding, Shapley feature attributions, cohort fairness monitoring, and mandatory-rationale human overrides.

## Technology Stack
- **Frontend**: React 19, Vite 6, TypeScript
- **Backend**: FastAPI, Python 3.14, scikit-learn, Pandas, PostgreSQL 16 (`15605`), Pytest

## Quick Start
```bash
cp .env.example .env
docker compose -f docker-compose.yml -f docker-compose.host.yml up -d postgres

cd backend && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn app.main:app --port 14205

cd ../frontend && npm install && npm run dev   # http://127.0.0.1:13205
```

