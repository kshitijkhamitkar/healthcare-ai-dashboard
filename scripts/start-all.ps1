$root = Split-Path $PSScriptRoot -Parent
Set-Location $root

Write-Host "Starting Healthcare AI Dashboard..." -ForegroundColor Cyan

# 1) Database
Write-Host "`n[1/3] Starting Postgres (Docker)..."
docker compose up -d
if ($LASTEXITCODE -ne 0) {
  Write-Host "Docker failed. Is Docker Desktop running?" -ForegroundColor Red
  exit 1
}

# 2) API
Write-Host "`n[2/3] Starting API on http://localhost:8001 ..."
$apiDir = Join-Path $root "services\api"
$uvicorn = Join-Path $apiDir ".venv\Scripts\uvicorn.exe"
if (-not (Test-Path $uvicorn)) {
  Write-Host "Missing API venv. Run: cd services\api; python -m venv .venv; .\.venv\Scripts\pip install -r requirements.txt" -ForegroundColor Red
  exit 1
}
Start-Process -FilePath $uvicorn -ArgumentList "app.main:app","--reload","--port","8001" -WorkingDirectory $apiDir -WindowStyle Minimized

# 3) Web
Write-Host "`n[3/3] Starting Web on http://localhost:3000 ..."
$webDir = Join-Path $root "apps\web"
Start-Process -FilePath "npm" -ArgumentList "run","dev" -WorkingDirectory $webDir -WindowStyle Minimized

Write-Host "`nDone. Open:" -ForegroundColor Green
Write-Host "  Dashboard: http://localhost:3000"
Write-Host "  API docs:  http://localhost:8001/docs"
Write-Host "`nTo stop everything later, run: .\scripts\stop-all.ps1"
