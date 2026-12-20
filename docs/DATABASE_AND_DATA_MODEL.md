# Database and Data Model — CreditLens: Explainable Credit Assessment (F05)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Database Technology
- Infrastructure images: postgres:16-alpine

## 2. Detected Entities / Tables
- `credit_model_versions`
- `credit_applications`
- `credit_decision_logs`

## 3. Entity Relationship Diagram
```mermaid
erDiagram
    credit_model_versions {
        int id PK
    }
    credit_applications {
        int id PK
    }
    credit_decision_logs {
        int id PK
    }
```

## 4. Migrations & Seed Data
- Schema creation and seed data are executed during service startup or via project migration commands documented in `DEVELOPMENT_AND_SETUP.md`.
