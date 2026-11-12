# Day 2 — Connect KPIs to Postgres

## What you built
- Hospital tables: `beds`, `er_visits`, `patient_stays`
- Synthetic seed data
- FastAPI endpoint `GET /kpis`
- Frontend cards load live numbers from the API

## Run locally

### 1) Database
```powershell
cd D:\healthcare-ai-dashboard
docker compose up -d
```

If DB already existed before seed files were added, load schema/data manually:
```powershell
Get-Content .\data\seeds\001_schema.sql, .\data\seeds\002_seed.sql | docker exec -i hospital_db psql -U hospital -d hospital_ops
```

### 2) API
```powershell
cd D:\healthcare-ai-dashboard\services\api
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 3) Web
```powershell
cd D:\healthcare-ai-dashboard\apps\web
npm run dev
```

Open http://localhost:3000 — badge should say **Live DB**.
