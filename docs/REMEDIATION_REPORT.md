# Remediation Report — CreditLens

## Summary of Changes (`audit/remediation`)
1. **Authentication & RBAC:** Added `users` table, salted `pbkdf2_hmac` password hashing, JWT (`HS256`) login with sliding-window rate limiting, `/auth/me`, and `ANALYST`/`UNDERWRITER`/`ADMIN` role checks. Derived `actor` from JWT on overrides.
2. **CORS & Config:** Added `config.py` with `python-dotenv`, explicit `CORS_ORIGINS`, `SEED_DEMO_ON_START`, and fail-fast production secret checks.
3. **Calibrated ML & Model Registry:** Replaced 8-row `_TRAIN_DF` with an 800-row calibrated synthetic credit dataset, 75/25 train/test split, real `roc_auc_score` (`0.7473`), and dynamic active model lookup.
4. **Validation & Error Handling:** Enforced `allow_inf_nan=False`, numeric bounds, non-empty stripped strings, and `Literal` cohorts; added sanitized `RequestValidationError` handler in `main.py` so `Infinity` returns `422` instead of `500`.
5. **Database Integrity & Concurrency:** Added `ForeignKey`s, `CheckConstraint`s, `JSONB` explanations, indexes, `with_for_update()` row locking + `409` no-op guard on override, `GET /applications/{id}/logs`, pagination, and SQL-aggregated `/fairness` with 4/5ths ratio.
6. **Frontend Modularity & UX:** Split `App.tsx` into `api.ts`, `types.ts`, `useCreditLens.ts`, `LoginView.tsx`, `FairnessBar.tsx`, `IntakeForm.tsx`, `ApplicationDetail.tsx`, and `styles.css`; fixed `422` crash, `VITE_API_URL`, cohort selector, stale `selected`, `<label>` accessibility, and mobile/tablet responsiveness.
7. **Repo Hygiene & Tests:** Untracked `.pyc` files, expanded `pytest` suite to 8 tests (94% coverage), and verified full Playwright E2E suite.
