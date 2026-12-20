# Business Logic and Workflows — CreditLens: Explainable Credit Assessment (F05)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Core Domain Workflows
```mermaid
sequenceDiagram
    participant U as User
    participant FE as Frontend
    participant API as Backend API
    participant DB as Database
    U->>FE: Submit domain action / query
    FE->>API: HTTP Request (JSON)
    API->>API: Validate & compute domain rules
    API->>DB: Persist / Query state
    DB-->>API: Rows / Result
    API-->>FE: JSON Response
    FE-->>U: Updated UI state
```

## 2. Implemented Feature Summary
# Project Status — CreditLens
- **Current Phase**: Phase 10 — Completed
- **Active Branch**: `dev` merged into `main`
- **Last Updated**: 2026-12-20

## Completed Functionality
- FastAPI + PostgreSQL 16 (`15605`) + scikit-learn + Pandas backend with feature validation, model registry (`CreditModelVersion`), Shapley linear feature explanations, cohort fairness monitoring, and human override audit logs (`CreditDecisionLog`).
- React 19 + Vite + TypeScript UI (`frontend/`) for applicant scoring, SHAP feature contribution inspection, fairness parity cards, and underwriter override.

## Verified Tests
- Backend Pytest (`backend/tests/test_creditlens.py`): **1 passed, 0 failed** against live PostgreSQL 16.
- Frontend TypeScript & Vite build (`tsc && vite build`): **passed**.

