# Codebase Guide — CreditLens: Explainable Credit Assessment (F05)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Directory & File Inventory
Total tracked source/config files (excluding `node_modules`, `.next`, `.git`, build caches): **21**

```text
.env
.env.example
.gitignore
CHANGELOG.md
PROJECT_STATUS.md
README.md
TESTING.md
docker-compose.host.yml
docker-compose.yml
backend/requirements.txt
backend/app/main.py
backend/app/models.py
backend/app/scoring.py
backend/tests/test_creditlens.py
frontend/index.html
frontend/package-lock.json
frontend/package.json
frontend/tsconfig.json
frontend/vite.config.ts
frontend/src/App.tsx
frontend/src/main.tsx
```

## 2. Entry Points & Key Files
- **Frontend entry/pages:**
- `frontend/src/App.tsx`
- **Test suites:**
- `backend/tests/test_creditlens.py`

## 3. Dependency Management
- **Backend packages:** fastapi, httpx, pandas, psycopg[binary], pytest, scikit-learn, sqlalchemy, uvicorn[standard]
- **Frontend packages:** @types/react, @types/react-dom, @vitejs/plugin-react, react, react-dom, typescript, vite
