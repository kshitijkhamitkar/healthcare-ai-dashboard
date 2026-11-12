# Push this project to GitHub (manual)

## Before you push (safety)

Confirm secrets are NOT staged:

```powershell
cd D:\healthcare-ai-dashboard
git status
```

These must stay local (gitignored):

- `services/api/.env` (Gemini key)
- `apps/web/.env.local`

If either appears under “Changes to be committed”, unstage and stop:

```powershell
git restore --staged services/api/.env apps/web/.env.local
```

---

## 1) Create empty GitHub repo

1. Open https://github.com/new  
2. Repository name: `healthcare-ai-dashboard`  
3. Description (suggested):

   `Hospital operations AI dashboard with live Postgres KPIs, charts, and Gemini chat (synthetic data).`

4. Public (for portfolio) or Private  
5. **Do not** add README / .gitignore / license on GitHub (you already have local files)  
6. Click **Create repository**

---

## 2) Commit local work

In VS Code terminal:

```powershell
cd D:\healthcare-ai-dashboard

git add .
git status
git commit -m "Add healthcare AI dashboard with KPIs, charts, and Gemini chat"
```

If git asks for user name/email, set them once (your info):

```powershell
git config user.name "Your Name"
git config user.email "your@email.com"
```

---

## 3) Connect remote and push

Replace `YOUR_USERNAME` with your GitHub username:

```powershell
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/healthcare-ai-dashboard.git
git push -u origin main
```

If `origin` already exists:

```powershell
git remote -v
git remote set-url origin https://github.com/YOUR_USERNAME/healthcare-ai-dashboard.git
git push -u origin main
```

Sign in when GitHub asks (browser / PAT).

---

## 4) Add GitHub About description

On the repo page → gear icon next to **About**:

- Description: `Hospital operations AI dashboard with live Postgres KPIs, charts, and Gemini chat (synthetic data).`
- Topics: `nextjs`, `fastapi`, `postgresql`, `healthcare`, `dashboard`, `gemini`, `typescript`, `python`
- Website (optional): leave blank until deployed

---

## Done

Repo URL will look like:

`https://github.com/YOUR_USERNAME/healthcare-ai-dashboard`
