# Code Quality Report — CreditLens

## File Size & Modularity (<= 200-Line Rule)
Every non-generated source file in `backend/` and `frontend/` is strictly `<= 200` lines:

| File | Lines | Role |
|---|---:|---|
| `backend/app/config.py` | 49 | Env loading, prod guards, CORS/JWT settings |
| `backend/app/models.py` | 117 | SQLAlchemy ORM, FKs, CheckConstraints, JSONB, indexes |
| `backend/app/auth.py` | 123 | PBKDF2 hashing, JWT, rate limiter, RBAC guards |
| `backend/app/schemas.py` | 52 | Strict Pydantic v2 request schemas |
| `backend/app/scoring.py` | 127 | 800-row calibrated dataset, train/test AUC, linear SHAP |
| `backend/app/seed.py` | 116 | Race-safe `ON CONFLICT DO NOTHING` seeding |
| `backend/app/routes_auth.py` | 70 | `/health`, `/auth/login`, `/auth/me`, `/models` |
| `backend/app/routes_credit.py` | 169 | `/applications`, `/override` (`with_for_update`), `/logs` |
| `backend/app/routes_fairness.py` | 54 | SQL-aggregated `/fairness` + 4/5ths parity ratio |
| `backend/app/main.py` | 55 | Lifespan, sanitized 422 handler, CORS, routers |
| `frontend/src/types.ts` | 67 | TypeScript domain interfaces |
| `frontend/src/api.ts` | 120 | `VITE_API_URL` client + FastAPI error parser |
| `frontend/src/hooks/useCreditLens.ts` | 163 | Auth & application state management |
| `frontend/src/components/LoginView.tsx` | 108 | Accessible sign-in view |
| `frontend/src/components/FairnessBar.tsx` | 56 | Cohort cards, 4/5ths ratio, model badge |
| `frontend/src/components/IntakeForm.tsx` | 111 | Labeled intake form + cohort selector |
| `frontend/src/components/ApplicationDetail.tsx` | 117 | SHAP breakdown, override controls, audit log |
| `frontend/src/App.tsx` | 110 | Top-level layout & list |
| `frontend/src/styles.css` | 91 | Responsive grid & accessible button styles |

## Hygiene & Static Checks
- Untracked 4 compiled `backend/**/__pycache__/*.pyc` files and updated `.gitignore` (`**/__pycache__/`, `*.pyc`, `test-results/`).
- Zero TypeScript errors (`tsc --noEmit`); zero React `dangerouslySetInnerHTML` sinks; zero deprecation warnings in app code (`lifespan` replaces `@app.on_event`).
