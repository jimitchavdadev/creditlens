# Testing — CreditLens
- `backend/tests/test_creditlens.py`: Verifies healthcheck, invalid feature rejection (`422`), risk banding & 6-feature SHAP explanation generation, human override with rationale, and fairness cohort metrics against live PostgreSQL 16.
- `frontend/`: Verified via `tsc && vite build`.
