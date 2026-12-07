# Healthcare AI Dashboard

Hospital **operations** dashboard with live KPIs, trend charts, and an AI assistant that answers questions using **Postgres data** (not guesses).

Built as a portfolio / learning project with **synthetic demo data only** — no real patient information.

![Stack](https://img.shields.io/badge/Next.js-TypeScript-black)
![Stack](https://img.shields.io/badge/FastAPI-Python-009688)
![Stack](https://img.shields.io/badge/PostgreSQL-Docker-336791)
![Stack](https://img.shields.io/badge/Gemini-AI_Chat-4285F4)

## Live Demo

- **App:** [healthcare-ai-dashboard-six.vercel.app](https://healthcare-ai-dashboard-six.vercel.app)
- **API docs:** [healthcare-ai-dashboard-78qq.onrender.com/docs](https://healthcare-ai-dashboard-78qq.onrender.com/docs)
- **Video:** [Watch 90-sec walkthrough](https://youtu.be/uPV6rQdB5Hc)

[![Healthcare AI Dashboard Demo](https://img.youtube.com/vi/uPV6rQdB5Hc/hqdefault.jpg)](https://youtu.be/uPV6rQdB5Hc)

### For recruiters (30 seconds)
1. Open the [live app](https://healthcare-ai-dashboard-six.vercel.app) (or watch the [demo video](https://youtu.be/uPV6rQdB5Hc))
2. Skim screenshots below
3. (Optional) Hit [API `/docs`](https://healthcare-ai-dashboard-78qq.onrender.com/docs) or clone and run locally

> Note: the free Render API may sleep when idle — first load can take ~30–60s.

---

## Screenshots

### Live KPI dashboard
![KPI dashboard with 8 hospital operations metrics](docs/images/01-dashboard-kpis.png)

### Operations charts
![Admissions vs discharges, ER pressure signals, bed status, occupancy by department](docs/images/02-operations-charts.png)

### AI Ops Assistant (Gemini, grounded in Postgres)
![AI chat answering ER wait-time question from live dashboard data](docs/images/03-ai-ops-chat.png)

---

## What it does

- **8 KPI cards** from a live database (ER arrivals, wait time, bed occupancy, stays, discharges, boarding, 30-day returns, left without being seen)
- **6 operations charts** (14-day trends + bed status)
- **AI Ops chat** — ask things like *“Why did ER wait time go up?”*; answers are grounded in SQL evidence + Gemini
- Local **Docker Postgres** with seed scripts
- Simple start/stop scripts and VS Code tasks

---

## Tech stack

| Layer | Tools |
|---|---|
| Frontend | Next.js, TypeScript, Tailwind CSS, Recharts |
| Backend | FastAPI, Python, psycopg |
| Database | PostgreSQL 16 (Docker) |
| AI | Google Gemini (`google-genai`) |
| Tooling | Docker Compose, VS Code tasks |

---

## Project structure

```text
healthcare-ai-dashboard/
├── apps/web/              # Next.js dashboard UI
├── services/api/          # FastAPI + KPI/charts/chat
├── data/seeds/            # SQL schema + synthetic data
├── docs/                  # Notes + screenshots + DEPLOY.md
│   └── images/            # README demo screenshots
├── scripts/               # start-all.ps1 / stop-all.ps1
├── docker-compose.yml     # Postgres
├── render.yaml            # Render Blueprint (API)
└── .vscode/tasks.json     # Start/Stop tasks
```

## Deploy remotely

Step-by-step (Neon + Render + Vercel): **[docs/DEPLOY.md](docs/DEPLOY.md)**

---

## Quick start

### Prerequisites

- Docker Desktop
- Node.js (LTS)
- Python 3.11+
- Gemini API key from [Google AI Studio](https://aistudio.google.com/app/api_keys)

### 1) Clone

```bash
git clone https://github.com/<YOUR_USERNAME>/healthcare-ai-dashboard.git
cd healthcare-ai-dashboard
```

### 2) Environment

Create `services/api/.env`:

```env
DATABASE_URL=postgresql://hospital:hospital@localhost:5432/hospital_ops
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-3.1-flash-lite
```

Create `apps/web/.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8001
```

> Never commit real API keys. `.env` files are gitignored.

### 3) Start database

```bash
docker compose up -d
```

If this is a fresh volume, schema/seed load automatically.  
If the DB already existed empty, load seeds:

```powershell
Get-Content .\data\seeds\001_schema.sql, .\data\seeds\002_seed.sql | docker exec -i hospital_db psql -U hospital -d hospital_ops
```

### 4) Start API

```powershell
cd services\api
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

### 5) Start web

```powershell
cd apps\web
npm install
npm run dev
```

Open:

- Dashboard: http://localhost:3000  
- API docs: http://localhost:8001/docs  

### One-command helpers (Windows)

```powershell
.\scripts\start-all.ps1
.\scripts\stop-all.ps1
```

Or in VS Code: **Tasks: Run Task** → `Start: All` / `Stop: All`.

---

## API endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/health` | API + DB health |
| GET | `/kpis` | 8 live KPI metrics |
| GET | `/charts` | Chart series for dashboard |
| POST | `/chat` | AI answer grounded in DB evidence |

Example chat:

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8001/chat `
  -ContentType "application/json" `
  -Body '{"question":"Why did ER wait time go up?"}'
```

---

## KPIs (plain English)

1. **ER Arrivals** — people who came to ER today  
2. **ER Wait Time** — average minutes before seeing a doctor  
3. **Bed Occupancy %** — how full the hospital is  
4. **Average Stay** — how many days patients stay  
5. **Discharges** — patients who left today  
6. **Waiting for Bed** — ER patients waiting for a room  
7. **30-Day Return Rate** — % who came back within 30 days  
8. **Left Without Being Seen** — % who quit waiting in ER  

---

## Important notes

- Uses **synthetic / fake IDs only** — not a clinical product
- AI narrates numbers computed in SQL; it should not invent KPIs
- Demo only — do not use for real medical decisions

---

## Roadmap / learning log

- Day 1: UI + placeholder KPIs  
- Day 2: Postgres + live KPIs  
- Day 3: Charts  
- Day 4: Gemini AI chat  

See `docs/DAY2.md`, `docs/DAY3.md`, `docs/DAY4.md`.

---

## License

MIT (or your preferred license)
