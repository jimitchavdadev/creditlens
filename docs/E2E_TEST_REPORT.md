# E2E Test Report — CreditLens

## Test Environment
- **Database:** PostgreSQL 16 (`postgres:16-alpine` on `127.0.0.1:25105`)
- **Backend:** FastAPI + Uvicorn (`127.0.0.1:28105`)
- **Frontend:** Built Vite bundle via `vite preview` (`127.0.0.1:29105`)
- **Browser:** Headless Chromium via Playwright

## Baseline E2E Findings (Pre-Remediation)
- **422 Crash:** Submitting `annual_income = -100` caused an unhandled `TypeError: Cannot read properties of undefined (reading 'map')` and unmounted `#root` (`innerHTML.length === 0`).
- **Missing Controls:** No cohort selector (`hasCohortSelector: false`); clicking `Approve` with empty rationale produced zero feedback (`emptyRationaleStatus: 0`).
- **Responsive Overflow:** `768x1024` (tablet) and `375x812` (mobile) both had `horizontalOverflow: true`.

## Remediated E2E Verification Results
All 11 E2E steps passed on a freshly reset PostgreSQL schema:
1. Unauthenticated access renders `CreditLens Sign In` (`test-results/e2e_login.png`).
2. Invalid login displays `Invalid email or password` alert without crashing.
3. `ANALYST` login shows read-only override notice (`Underwriter or Admin role required to override`).
4. Sign out and `UNDERWRITER` login succeeds.
5. Invalid submission (`annual_income = -100`) displays `[role="alert"]` validation error; `pageErrors: []`.
6. Submitting `Elena GroupA` (`GROUP_A`) and `Marcus GroupB` (`GROUP_B`) scores both, renders 6 SHAP features, model version `clf-logreg-v2`, and updates 4/5ths parity ratio.
7. Short rationale (`"no"`) shows inline validation alert.
8. Valid override (`"Verified collateral & co-signer documentation"`) updates decision to `APPROVED`, renders `Decision Audit Log (1)`, and persists across `page.reload()`.
9. Responsive viewports (`1280x800`, `768x1024`, `375x812`) all passed with `horizontalOverflow: false` (`test-results/e2e_desktop.png`, `e2e_tablet.png`, `e2e_mobile.png`).
10. `pageErrors: []`, `unexpectedConsoleErrors: []`.
