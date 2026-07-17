# setup_dev_env.ps1
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "==> Creating backend virtual environment..." -ForegroundColor Cyan
$venv = Join-Path $root "backend\venv"
if (-not (Test-Path $venv)) {
    python -m venv $venv
}

Write-Host "==> Installing backend dependencies..." -ForegroundColor Cyan
& (Join-Path $venv "Scripts\pip.exe") install -r (Join-Path $root "backend\requirements.txt")

Write-Host "==> Installing frontend dependencies..." -ForegroundColor Cyan
Push-Location (Join-Path $root "frontend")
npm install
Pop-Location

Write-Host "Setup complete. Run .\run_dev.bat (auto-reload) or .\run.bat (no reload)." -ForegroundColor Green
