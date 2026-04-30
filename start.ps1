# Voice Assistant — PowerShell Launcher
Write-Host "================================" -ForegroundColor Cyan
Write-Host "Voice Assistant" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
$pythonCheck = python --version 2>$null
if (-not $pythonCheck) {
    Write-Host "ERROR: Python not found. Install from python.org" -ForegroundColor Red
    pause
    exit 1
}
Write-Host "Python: $pythonCheck"

# Check .env
if (-not (Test-Path .env)) {
    Write-Host "WARNING: .env not found. Copy .env.example and add your API key." -ForegroundColor Yellow
}

# Install dependencies (quiet)
Write-Host "Checking dependencies..." -NoNewline
pip install -r requirements.txt | Out-Null
Write-Host " OK" -ForegroundColor Green

Write-Host ""
Write-Host "Starting assistant..." -ForegroundColor Cyan
Write-Host "-------------------------------"

python main.py
