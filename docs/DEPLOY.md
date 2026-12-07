# Deploy Healthcare AI Dashboard (Remote)

Stack used for free/cheap hosting:

| Piece | Service |
|---|---|
| Database | Neon Postgres |
| API | Render (FastAPI) |
| Frontend | Vercel (Next.js) |
| AI | Google Gemini API key |

---

## 1) Neon database

1. Create account at https://console.neon.tech
2. **New Project** → name `healthcare-ai-dashboard` → Create
3. Click **Connect** → copy the **pooled** connection string (`...-pooler...neon.tech...`)
4. Open **SQL Editor** in Neon
5. Paste and run, in order:
   - contents of `data/seeds/001_schema.sql`
   - contents of `data/seeds/002_seed.sql`
6. Keep the connection string for Render (`DATABASE_URL`)

Tip: if Neon URL starts with `postgres://`, that’s fine — the API normalizes it and adds `sslmode=require`.

---

## 2) Render API

1. Go to https://dashboard.render.com
2. **New** → **Web Service** → connect GitHub repo `healthcare-ai-dashboard`
3. Settings:
   - **Root Directory:** `services/api`
   - **Runtime:** Python
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Environment variables:

```env
DATABASE_URL=<paste Neon connection string>
GEMINI_API_KEY=<your Gemini key>
GEMINI_MODEL=gemini-3.1-flash-lite
CORS_ORIGINS=https://YOUR-VERCEL-APP.vercel.app
```

5. Deploy
6. Copy API URL, e.g. `https://healthcare-ai-api.onrender.com`
7. Test:
   - `https://.../health`
   - `https://.../docs`
   - `https://.../kpis`

Note: free Render services sleep after idle; first request can take ~30–60s.

---

## 3) Vercel frontend

1. Go to https://vercel.com
2. **Add New Project** → import `healthcare-ai-dashboard`
3. Settings:
   - **Root Directory:** `apps/web`
   - Framework: Next.js (auto)
4. Environment variable:

```env
NEXT_PUBLIC_API_URL=https://YOUR-RENDER-API.onrender.com
```

5. Deploy
6. Copy frontend URL, e.g. `https://healthcare-ai-dashboard.vercel.app`

---

## 4) Wire CORS

Back in Render → Environment:

```env
CORS_ORIGINS=https://healthcare-ai-dashboard.vercel.app
```

Redeploy API (or restart) after saving.

If you also use a custom domain, add it comma-separated:

```env
CORS_ORIGINS=https://healthcare-ai-dashboard.vercel.app,https://www.yourdomain.com
```

---

## 5) Update GitHub README / resume

Add at top of README:

```md
## Live Demo
- App: https://YOUR-APP.vercel.app
- API docs: https://YOUR-API.onrender.com/docs
- Video: https://youtu.be/uPV6rQdB5Hc
```

Resume link example:

`Source | Live Demo | Video`

---

## Checklist

- [ ] Neon DB created + schema/seed applied
- [ ] Render API `/health` returns `database: connected`
- [ ] Render `/kpis` returns 8 metrics
- [ ] Vercel app loads KPI cards (not “API offline”)
- [ ] AI chat works with Gemini key
- [ ] CORS includes exact Vercel URL (https, no trailing slash)
