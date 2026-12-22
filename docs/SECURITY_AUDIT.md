# Security Audit — CreditLens

## Baseline Vulnerabilities (Pre-Remediation)
1. **Unauthenticated API & Spoofable Audit Actor (P0):** All endpoints lacked auth; `OverrideRequest.actor` accepted any client-supplied string (`ceo@forged.evil` verified via `curl` -> `HTTP 200`).
2. **Insecure CORS (P0):** `allow_origins=["*"]` with `allow_credentials=True` reflected `Origin: https://evil.example`.
3. **DoS / 500 via `Infinity` Float (P1):** `annual_income: Infinity` bypassed `<= 0` checks and triggered `500 Internal Server Error`.
4. **Hardcoded Prod Secrets & Auto-Seeding (P1):** Default DB credentials and no `SEED_DEMO_ON_START` guard.

## Remediated Security Posture
- **Authentication & Password Storage:** JWT (`HS256`, configurable expiry) via `PyJWT`; per-user random 16-byte hex salt + `hashlib.pbkdf2_hmac("sha256", ..., 200_000)` + `hmac.compare_digest`.
- **RBAC & Audit Integrity:** `ANALYST` (read + score), `UNDERWRITER` (+ override), `ADMIN` (full); `actor` is derived exclusively from the verified JWT user (`user.email`).
- **Rate Limiting:** Sliding-window `InMemoryRateLimiter` on `POST /api/v1/auth/login` (`429` after threshold, verified in `test_login_rate_limiting`).
- **CORS:** Explicit `CORS_ORIGINS` list from environment; `https://evil.example` receives no `access-control-allow-origin` header (`test_cors_rejects_evil_origin`).
- **Input Validation:** Pydantic v2 `ConfigDict(extra="forbid")`, `allow_inf_nan=False`, numeric bounds, stripped non-empty strings, and sanitized `RequestValidationError` handler returning `422`.
- **Production Safety:** `CREDITLENS_ENV=production` requires explicit `DATABASE_URL` and `JWT_SECRET` (>=16 chars) and defaults `SEED_DEMO_ON_START=false`.
