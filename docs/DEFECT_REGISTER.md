# Defect Register — CreditLens

| ID | Severity | Defect Summary | Baseline Evidence | Remediation & Status |
|---|---|---|---|---|
| DEF-01 | **P0** | Unauthenticated access to all endpoints & client-spoofable `actor` | `GET /applications` -> 200; `POST /override` accepted `actor: "ceo@forged.evil"` | **Fixed**: JWT auth + RBAC (`ANALYST`/`UNDERWRITER`/`ADMIN`); `actor` derived from JWT (`routes_credit.py`). |
| DEF-02 | **P0** | Wildcard CORS (`*`) with `allow_credentials=True` | `Origin: https://evil.example` reflected in `access-control-allow-origin` | **Fixed**: Explicit `CORS_ORIGINS` list from env (`config.py`, `main.py`). |
| DEF-03 | **P0** | 8-row toy `_TRAIN_DF` & fabricated `auc_score=0.94` | `scoring.py:16-25`, `main.py:28,121` | **Fixed**: 800-row calibrated dataset with 75/25 split, real `roc_auc_score=0.7473`, dynamic active model lookup. |
| DEF-04 | **P1** | React crash (`TypeError`) on API `422` error | Playwright `-100` income -> `bodyHtmlAfter422: 0`, `Cannot read properties of undefined (reading 'map')` | **Fixed**: `apiFetch` checks `res.ok`, parses FastAPI errors, displays `role="alert"` banner. |
| DEF-05 | **P1** | Hardcoded `GROUP_A` & ignored `VITE_API_URL` | `App.tsx:26,64` | **Fixed**: Cohort `<select>` (`GROUP_A`/`GROUP_B`/`GROUP_C`) + `import.meta.env.VITE_API_URL`. |
| DEF-06 | **P1** | `Infinity` float `500`, whitespace name, rogue cohort | `curl` `Infinity` -> `HTTP 500`; `"   "` + `"ROGUE_COHORT"` -> `HTTP 201` | **Fixed**: `allow_inf_nan=False`, bounds, `Literal` cohort, sanitized `RequestValidationError` 422 handler. |
| DEF-07 | **P1** | Write-only `CreditDecisionLog`, no row lock, stale UI `selected` | No `GET` logs endpoint; silent blank rationale in UI | **Fixed**: `GET /applications/{id}/logs`, `with_for_update()`, `409` no-op check, UI refreshes `selected` & logs. |
| DEF-08 | **P1** | Missing DB `ForeignKey`s, `CheckConstraint`s, indexes, `JSONB` | `models.py:22-58` | **Fixed**: FKs, CheckConstraints, `JSONB` variant, indexes on `created_at` & `application_id`. |
| DEF-09 | **P1** | `.env` not loaded; hardcoded DB/JWT secrets in prod | `models.py:6-9` | **Fixed**: `python-dotenv` in `config.py`; prod mode requires `DATABASE_URL` & `JWT_SECRET`. |
| DEF-10 | **P1** | Startup seeding race condition & deprecated `@app.on_event` | `main.py:48` | **Fixed**: `lifespan` + `pg_insert(...).on_conflict_do_nothing()` + `SEED_DEMO_ON_START`. |
| DEF-11 | **P1** | Unbounded `/applications`, in-memory `/fairness`, no parity ratio | `main.py:82-84,152-168` | **Fixed**: `limit`/`offset` pagination; SQL aggregation + 4/5ths `disparate_impact_ratio`. |
| DEF-12 | **P2** | Unused `/models`, unlabeled inputs, non-semantic `div`, tablet/mobile overflow | `App.tsx:104-140`, Playwright `tablet/mobile horizontalOverflow: true` | **Fixed**: Model badge wired, `<label>`s, `<button>` rows, responsive CSS (`0` overflow). |
| DEF-13 | **P2** | Compiled `.pyc` files tracked in Git | `git ls-files` showed 4 `.pyc` files | **Fixed**: Untracked via `git rm --cached` and updated `.gitignore` with `**/__pycache__/`. |
