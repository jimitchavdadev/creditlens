# CreditLens — Explainable Credit Risk & Fairness Platform

CreditLens is a full-stack credit-underwriting intelligence platform combining calibrated logistic-regression scoring, additive feature attributions, cohort fairness monitoring, role-based access control, and an immutable human-override audit trail.

![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5.8-3178C6?logo=typescript&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)

---

## Table of Contents

1. [Problem Statement & Value Proposition](#1-problem-statement--value-proposition)
2. [Key Capabilities](#2-key-capabilities)
3. [Application Screenshots & Visual Verification](#3-application-screenshots--visual-verification)
4. [Technology Stack](#4-technology-stack)
5. [System Architecture](#5-system-architecture)
6. [Major Workflows](#6-major-workflows)
7. [Database & Data Model](#7-database--data-model)
8. [API Overview](#8-api-overview)
9. [Authentication & Security](#9-authentication--security)
10. [Project Directory Structure](#10-project-directory-structure)
11. [Local Setup & Running the Application](#11-local-setup--running-the-application)
12. [Automated Testing & Verification Results](#12-automated-testing--verification-results)
13. [Deployment Notes](#13-deployment-notes)
14. [Limitations & Known Issues](#14-limitations--known-issues)
15. [Development Roadmap](#15-development-roadmap)
16. [Documentation Index](#16-documentation-index)
17. [Contributing](#17-contributing)

---

## 1. Problem Statement & Value Proposition

Automated credit-scoring pipelines frequently operate as opaque black boxes: underwriters cannot inspect why an applicant was flagged for manual review or declined, fairness disparities across demographic cohorts go unnoticed, and manual overrides lack accountable audit logs.

CreditLens addresses these gaps by:
- Producing **deterministic, calibrated risk probabilities** and **4-tier risk bands** (`LOW`, `MODERATE`, `HIGH`, `VERY_HIGH`).
- Explaining every decision with **6 per-feature log-odds attributions** (`annual_income`, `debt_to_income`, `credit_history_months`, `missed_payments`, `utilization_pct`, `loan_amount`).
- Monitoring **cohort approval-rate parity** (`GROUP_A`, `GROUP_B`, `GROUP_C`) with the 4/5ths disparate-impact ratio (`>= 0.80` pass threshold).
- Enforcing **RBAC-protected, mandatory-rationale human overrides** persisted to an append-only `credit_decision_logs` audit trail.

---

## 2. Key Capabilities

| Capability | Implementation Summary |
|---|---|
| **Calibrated Credit Scoring** | `StandardScaler` + `LogisticRegression` trained on an 800-row stratified synthetic credit dataset (`75/25` train/test split) with held-out `roc_auc_score` (`0.7473`) persisted to `credit_model_versions`. |
| **Feature Attributions** | Exact additive linear log-odds contributions computed per feature against scaled training centroids. |
| **Cohort Fairness Monitoring** | SQL-grouped cohort statistics (`count`, `approved`, `approval_rate`, `mean_prob`) and 4/5ths disparate-impact parity check. |
| **Human-in-the-Loop Override** | Row-locked (`SELECT ... FOR UPDATE`) override workflow requiring `UNDERWRITER` or `ADMIN` role and a minimum 5-character rationale; blocks no-op overrides. |
| **Model Registry** | Tracks active model metadata (`clf-logreg-v2`, algorithm, dataset size, held-out AUC) in PostgreSQL. |
| **Role-Based Access Control** | JWT-authenticated `ANALYST` (read-only), `UNDERWRITER` (assess + override), and `ADMIN` roles. |

---

## 3. Application Screenshots & Visual Verification

All screenshots below were captured from the live application running against PostgreSQL 16, FastAPI/Uvicorn, and the Vite React 19 frontend.

### Sign-In Gate (`docs/assets/screenshots/login.png`)
![CreditLens Sign-In](docs/assets/screenshots/login.png)

### Underwriter Dashboard & Fairness Bar (`docs/assets/screenshots/dashboard.png`)
![CreditLens Dashboard](docs/assets/screenshots/dashboard.png)

### Applicant Assessment, SHAP Attributions & Persisted Override Audit Log (`docs/assets/screenshots/workflow-completed.png`)
![CreditLens Workflow Completed](docs/assets/screenshots/workflow-completed.png)

### Responsive Mobile Layout — `375x812` (`docs/assets/screenshots/mobile-dashboard.png`)
![CreditLens Mobile Dashboard](docs/assets/screenshots/mobile-dashboard.png)

| Screenshot | What It Demonstrates | Verification Reference |
|---|---|---|
| `docs/assets/screenshots/login.png` | Unauthenticated users are gated at the Sign-In view | `test_auth_and_security.py` + E2E step 1 |
| `docs/assets/screenshots/dashboard.png` | Cohort fairness parity bar, active model registry (`clf-logreg-v2`), applicant queue, and intake form | `test_credit_and_fairness.py` + E2E step 4 |
| `docs/assets/screenshots/workflow-completed.png` | New `GROUP_B` applicant scored, 6 feature attributions rendered, and `APPROVED` override persisted with `Decision Audit Log` | E2E steps 6–8 |
| `docs/assets/screenshots/mobile-dashboard.png` | Single-column responsive layout at `375x812` with `0` horizontal overflow | E2E step 9 |

---

## 4. Technology Stack

- **Backend**: Python 3.14, FastAPI (`>=0.115.0`), Uvicorn (`>=0.34.0`), SQLAlchemy (`>=2.0.39`), `psycopg[binary]` (`>=3.2.6`), `PyJWT` (`>=2.10.0`), `python-dotenv` (`>=1.0.1`)
- **ML & Data**: `scikit-learn` (`>=1.6.0`), `pandas` (`>=2.2.3`), `numpy`
- **Database**: PostgreSQL 16 (`postgres:16-alpine`)
- **Frontend**: React 19, TypeScript 5.8, Vite 6
- **Testing**: Pytest (`>=8.3.5`), `pytest-cov`, `httpx`, Playwright (Chromium)

---

## 5. System Architecture

```mermaid
flowchart LR
    Browser["React 19 SPA (Vite)"] -->|"Bearer JWT + JSON"| API["FastAPI API (/api/v1)"]
    API --> Auth["auth.py (PBKDF2 + HS256 JWT + Rate Limiter)"]
    API --> Scoring["scoring.py (StandardScaler + LogisticRegression)"]
    API --> Routes["routes_credit.py / routes_fairness.py"]
    Auth --> PG[("PostgreSQL 16")]
    Routes --> PG
```

- **Backend Entrypoint**: `backend/app/main.py` initializes schema (`Base.metadata.create_all`), runs race-safe seeding (`seed_if_empty`), configures strict `CORS_ORIGINS`, and mounts `routes_auth`, `routes_credit`, and `routes_fairness`.
- **Frontend Entrypoint**: `frontend/src/App.tsx` + `frontend/src/hooks/useCreditLens.ts` manage JWT session restoration, intake assessment, row selection, override submission, and error banners.

---

## 6. Major Workflows

1. **Authentication & Session Restore**: User signs in via `POST /api/v1/auth/login` (rate-limited per IP+email). The JWT is validated on subsequent requests via `GET /api/v1/auth/me` and protected endpoints.
2. **Applicant Assessment (`POST /api/v1/applications`)**: `UNDERWRITER`/`ADMIN` submits 6 financial features + cohort (`GROUP_A`/`GROUP_B`/`GROUP_C`). Pydantic rejects `NaN`/`Infinity` and out-of-range values (`422`). `scoring.py` returns `default_probability`, `risk_band`, `decision`, and 6 feature attributions, persisted with a FK to the active `CreditModelVersion`.
3. **Human Override (`POST /api/v1/applications/{id}/override`)**: `UNDERWRITER`/`ADMIN` submits `APPROVED` or `DECLINED` with a mandatory rationale (`>= 5` chars). The backend acquires a `FOR UPDATE` row lock, rejects no-op overrides (`400`), derives `actor` from the authenticated JWT user, and writes a `CreditDecisionLog` row.
4. **Fairness Monitoring (`GET /api/v1/fairness`)**: Aggregates decided applications per cohort and computes the 4/5ths disparate-impact ratio.

---

## 7. Database & Data Model

| Table | Primary Key | Key Columns & Constraints |
|---|---|---|
| `users` | `id` (String 64) | `email` (unique), `password_hash` (`pbkdf2_sha256` with random 16-byte salt), `role` (`CHECK` in `ANALYST`, `UNDERWRITER`, `ADMIN`), `is_active` |
| `credit_model_versions` | `id` (String 64) | `algorithm`, `auc_score` (`[0, 1]`), `status`, `created_at` |
| `credit_applications` | `id` (String 64) | `applicant_name`, `applicant_group` (`GROUP_A`/`GROUP_B`/`GROUP_C`), 6 numeric `CHECK`-constrained features, `risk_band`, `decision`, `explanations_json` (`JSONB`), `model_version_id` (FK -> `credit_model_versions.id`), indexed `created_at` |
| `credit_decision_logs` | `id` (String 64) | `application_id` (FK -> `credit_applications.id`, indexed), `previous_decision`, `new_decision`, `rationale`, `actor`, `created_at` |

---

## 8. API Overview

| Method & Path | Auth / Role | Purpose |
|---|---|---|
| `GET /api/v1/health` | Public | DB connectivity check (`200` ok / `503` degraded) |
| `POST /api/v1/auth/login` | Public (rate-limited) | Authenticate email + password, return HS256 JWT |
| `GET /api/v1/auth/me` | Authenticated | Return current user profile & role |
| `GET /api/v1/models` | Authenticated | List model registry versions |
| `GET /api/v1/applications` | Authenticated | Paginated list (`limit`, `offset`) ordered by `created_at DESC` |
| `POST /api/v1/applications` | `UNDERWRITER`, `ADMIN` | Score and persist a new credit application |
| `POST /api/v1/applications/{id}/override` | `UNDERWRITER`, `ADMIN` | Row-locked decision override + audit log write |
| `GET /api/v1/applications/{id}/logs` | Authenticated | Fetch decision audit log history for an application |
| `GET /api/v1/fairness` | Authenticated | Cohort approval rates & 4/5ths parity ratio |

---

## 9. Authentication & Security

- **Password Hashing**: `PBKDF2-HMAC-SHA256` with `120,000` iterations and a unique 16-byte random salt per user (`backend/app/auth.py`).
- **JWT Enforcement**: HS256 tokens validated against active DB users (`is_active=True`). Production mode (`CREDITLENS_ENV=production`) fails fast if `JWT_SECRET` is `< 32` characters.
- **Brute-Force Protection**: Sliding-window login rate limiter (`10` attempts / `60s` per IP+email -> `429`).
- **CORS & Input Safety**: Explicit `CORS_ORIGINS` allowlist; `allow_inf_nan=False` and `math.isfinite` checks prevent `NaN`/`Infinity` poisoning.

---

## 10. Project Directory Structure

```text
creditlens/
├── backend/
│   ├── app/
│   │   ├── auth.py              # PBKDF2, HS256 JWT, RBAC dependencies, rate limiter
│   │   ├── config.py            # Env config, CORS, production JWT_SECRET guard
│   │   ├── main.py              # FastAPI app, lifespan seeding, health endpoint
│   │   ├── models.py            # SQLAlchemy ORM + FK/Check constraints
│   │   ├── routes_auth.py       # /auth/login, /auth/me
│   │   ├── routes_credit.py     # /models, /applications, /override, /logs
│   │   ├── routes_fairness.py   # /fairness cohort & disparate impact endpoint
│   │   ├── schemas.py           # Strict Pydantic v2 request/response schemas
│   │   ├── scoring.py           # 800-row dataset, LogisticRegression, log-odds attributions
│   │   └── seed.py              # Race-safe demo user & application seeding
│   └── tests/
│       ├── conftest.py
│       ├── test_auth_and_security.py
│       └── test_credit_and_fairness.py
├── frontend/
│   └── src/
│       ├── App.tsx
│       ├── api.ts
│       ├── types.ts
│       ├── hooks/useCreditLens.ts
│       └── components/          # LoginView, FairnessBar, IntakeForm, ApplicationDetail
└── docs/                        # Architecture, DB, API, Security & 8 Audit Reports
```

---

## 11. Local Setup & Running the Application

1. **Configure environment**:
   ```bash
   cp .env.example .env
   ```
2. **Start PostgreSQL 16**:
   ```bash
   docker compose -f docker-compose.yml -f docker-compose.host.yml up -d
   ```
3. **Start Backend (`http://127.0.0.1:14205`)**:
   ```bash
   python3 -m venv .venv && source .venv/bin/activate
   pip install -r backend/requirements.txt
   set -a && source .env && set +a
   uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 14205
   ```
4. **Start Frontend (`http://127.0.0.1:5173`)**:
   ```bash
   cd frontend && npm install
   VITE_API_URL=http://127.0.0.1:14205/api/v1 npm run dev
   ```
   Seeded demo accounts (when `SEED_DEMO_ON_START=true`):
   - `underwriter@creditlens.local` / `Underwriter123!` (`UNDERWRITER`)
   - `analyst@creditlens.local` / `Analyst123!` (`ANALYST`)
   - `admin@creditlens.local` / `Admin123!` (`ADMIN`)

---

## 12. Automated Testing & Verification Results

```bash
# Backend unit & integration tests against PostgreSQL 16
cd backend
PYTHONPATH=. DATABASE_URL=postgresql+psycopg://creditlens:creditlens_dev_password@127.0.0.1:15605/creditlens \
JWT_SECRET=test-jwt-secret-key-at-least-32-bytes SEED_DEMO_ON_START=true \
pytest tests -v --cov=app --cov-report=term-missing

# Frontend typecheck & production build
cd ../frontend && npx tsc --noEmit && npm run build
```

| Verification Suite | Result | Scope |
|---|---|---|
| **Pytest (`backend/tests`)** | **8 passed, 0 failed (94% coverage)** | Health `200`/`503`, `401`/`403` RBAC, login `429` rate limit, CORS, `422` validation, scoring, override audit log, fairness parity |
| **Frontend Build** | **Passed (`0` TS errors)** | `tsc --noEmit` + `vite build` |
| **Playwright E2E (Chromium)** | **Passed (`0` page errors)** | Login, `422` alert handling without crash, `GROUP_B` scoring, reload persistence, desktop/tablet/mobile (`0` overflow) |

---

## 13. Deployment Notes

- Set `CREDITLENS_ENV=production`, `SEED_DEMO_ON_START=false`, a cryptographically random `JWT_SECRET` (`>= 32` chars), explicit `CORS_ORIGINS`, and a managed PostgreSQL 16 instance.
- `docker-compose.yml` provisions PostgreSQL 16 locally; containerize/deploy backend behind TLS termination.

---

## 14. Limitations & Known Issues

- **Synthetic Training Data**: `scoring.py` trains on a deterministic 800-row synthetic credit dataset rather than historical loan-performance records.
- **Schema Management**: Uses SQLAlchemy `Base.metadata.create_all` at startup rather than versioned Alembic migrations.
- **Single-Process Rate Limiting**: The sliding-window login rate limiter is in-memory; multi-worker production deployments should back it with Redis.
- **JWT Storage**: The SPA stores JWTs in `localStorage`; `HttpOnly` cookies are recommended for hardened production deployments.

---

## 15. Development Roadmap

- Introduce Alembic migrations for schema evolution.
- Replace in-memory rate limiting with Redis-backed throttling.
- Add model retraining pipeline and drift monitoring against real repayment outcomes.

---

## 16. Documentation Index

- [AUDIT_REPORT.md](docs/AUDIT_REPORT.md) | [FINAL_QUALITY_REPORT.md](docs/FINAL_QUALITY_REPORT.md)
- [FEATURE_VERIFICATION_MATRIX.md](docs/FEATURE_VERIFICATION_MATRIX.md) | [DEFECT_REGISTER.md](docs/DEFECT_REGISTER.md)
- [SECURITY_AUDIT.md](docs/SECURITY_AUDIT.md) | [CODE_QUALITY_REPORT.md](docs/CODE_QUALITY_REPORT.md)
- [E2E_TEST_REPORT.md](docs/E2E_TEST_REPORT.md) | [REMEDIATION_REPORT.md](docs/REMEDIATION_REPORT.md)
- [SYSTEM_ARCHITECTURE.md](docs/SYSTEM_ARCHITECTURE.md) | [DATABASE_AND_DATA_MODEL.md](docs/DATABASE_AND_DATA_MODEL.md) | [API_AND_INTEGRATIONS.md](docs/API_AND_INTEGRATIONS.md)

---

## 17. Contributing

1. Branch from `audit/remediation` or `dev`.
2. Keep non-generated source files `<= 200` lines.
3. Run `pytest` against PostgreSQL 16 and `tsc --noEmit && npm run build` before opening a pull request.

## License

Copyright 2026 Jimit Chavda. Licensed under the [Apache License, Version 2.0](LICENSE).
