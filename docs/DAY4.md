# Day 4 — AI Chat

## What you added
- `POST /chat` endpoint
- Gemini answers grounded in live Postgres analytics
- Chat panel on the dashboard with suggested questions

## How it works
1. Backend runs SQL for KPIs / ER trends / wait comparison
2. Sends those numbers + your question to Gemini
3. Gemini explains using only that evidence
4. UI shows answer + evidence snapshot

## Setup
1. Put `GEMINI_API_KEY=...` in `services/api/.env`
2. Optional: `GEMINI_MODEL=gemini-3.1-flash-lite`
3. Restart API
4. Open http://localhost:3000 and use the AI panel

## Test
```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8000/chat -ContentType "application/json" -Body '{"question":"Why did ER wait time go up?"}'
```
