Write-Host "Stopping Healthcare AI Dashboard..." -ForegroundColor Cyan

# Stop Next.js / node on port 3000
Get-NetTCPConnection -LocalPort 3000 -ErrorAction SilentlyContinue |
  Select-Object -ExpandProperty OwningProcess -Unique |
  ForEach-Object {
    if ($_ -and $_ -ne 0) {
      Write-Host "Stopping process on port 3000 (PID $_)"
      Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue
    }
  }

# Stop API on 8000/8001
foreach ($port in 8000, 8001) {
  Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue |
    Select-Object -ExpandProperty OwningProcess -Unique |
    ForEach-Object {
      if ($_ -and $_ -ne 0) {
        Write-Host "Stopping process on port $port (PID $_)"
        Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue
      }
    }
}

# Stop any leftover uvicorn related to this project
Get-CimInstance Win32_Process |
  Where-Object { $_.CommandLine -match 'healthcare-ai-dashboard' -and $_.CommandLine -match 'uvicorn' } |
  ForEach-Object {
    Write-Host "Stopping uvicorn PID $($_.ProcessId)"
    Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue
  }

# Stop Postgres container
Set-Location (Split-Path $PSScriptRoot -Parent)
docker compose stop db 2>$null
if ($LASTEXITCODE -eq 0) {
  Write-Host "Stopped Docker database (hospital_db)" -ForegroundColor Green
} else {
  Write-Host "Docker DB stop skipped or already stopped" -ForegroundColor Yellow
}

Write-Host "All stopped." -ForegroundColor Green
