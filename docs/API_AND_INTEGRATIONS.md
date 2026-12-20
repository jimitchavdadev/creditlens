# API and Integrations — CreditLens: Explainable Credit Assessment (F05)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. API Architecture
JSON-over-HTTP REST API serving the frontend application and automated test clients.

## 2. Detected Endpoints
- `GET /api/v1/health`
- `GET /api/v1/models`
- `GET /api/v1/applications`
- `POST /api/v1/applications`
- `POST /api/v1/applications/{app_id}/override`
- `GET /api/v1/fairness`

## 3. Validation & Error Responses
- Malformed JSON or missing required parameters return `400 Bad Request` or `422 Unprocessable Entity`.
- Missing resources return `404 Not Found`.
