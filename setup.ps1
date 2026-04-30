# Voice Screen Agent - Windows Setup Script
# Run this in PowerShell as Administrator: powershell -ExecutionPolicy Bypass -File setup.ps1

Write-Host "=== Voice Agent Setup for Windows ===" -ForegroundColor Cyan

# Check Python
Write-Host "`n[1/6] Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version
    Write-Host "Found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "Python not found! Please install Python 3.10+ from python.org" -ForegroundColor Red
    exit 1
}

# Install Python dependencies
Write-Host "`n[2/6] Installing Python dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "Failed to install Python packages" -ForegroundColor Red
    exit 1
}
Write-Host "Dependencies installed." -ForegroundColor Green

# Download VOSK model (optional, ~40MB)
Write-Host "`n[3/6] Downloading VOSK offline speech model (~40MB)..." -ForegroundColor Yellow
$modelDir = "models"
$modelUrl = "https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip"
$modelZip = "vosk-model-small-en-us-0.15.zip"

if (-Not (Test-Path $modelDir)) {
    New-Item -ItemType Directory -Force -Path $modelDir | Out-Null
}

if (-Not (Test-Path "$modelDir\vosk-model-small-en-us-0.15\am\")) {
    Write-Host "Downloading VOSK model..."
    Invoke-WebRequest -Uri $modelUrl -OutFile $modelZip
    Write-Host "Extracting model..."
    Expand-Archive -Path $modelZip -DestinationPath $modelDir -Force
    Remove-Item $modelZip
    Write-Host "VOSK model installed to $modelDir\" -ForegroundColor Green
} else {
    Write-Host "VOSK model already exists." -ForegroundColor Green
}

# Check for Tesseract
Write-Host "`n[4/6] Checking Tesseract OCR..." -ForegroundColor Yellow
$tesseractPaths = @(
    "C:\Program Files\Tesseract-OCR\tesseract.exe",
    "C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"
)

$foundTesseract = $false
foreach ($path in $tesseractPaths) {
    if (Test-Path $path) {
        Write-Host "Found Tesseract at: $path" -ForegroundColor Green
        $foundTesseract = $true
        break
    }
}

if (-Not $foundTesseract) {
    Write-Host "`nTesseract not found!" -ForegroundColor Yellow
    Write-Host "Please install Tesseract OCR manually:" -ForegroundColor Cyan
    Write-Host "  1. Download from: https://github.com/UB-Mannheim/tesseract/wiki"
    Write-Host "  2. Run installer (choose 'Add to PATH')"
    Write-Host "  3. Restart this script after installation"
}

# Optional: Set up virtual environment
Write-Host "`n[5/6] Virtual environment setup (optional)..." -ForegroundColor Yellow
$choice = Read-Host "Create a virtual environment? (y/n)"
if ($choice -eq 'y' -or $choice -eq 'Y') {
    python -m venv venv
    Write-Host "Virtual environment created. Activate with: venv\Scripts\Activate.ps1" -ForegroundColor Green
}

# Final instructions
Write-Host "`n[6/6] Setup complete!" -ForegroundColor Cyan
Write-Host "`nNext steps:" -ForegroundColor Yellow
Write-Host "  1. (Optional) Set OPENAI_API_KEY environment variable for GPT intent parsing"
Write-Host "  2. Run: python voice_screen_agent.py"
Write-Host "  3. Hold SPACE and speak commands"
Write-Host "  4. Press CTRL+Q to exit"
Write-Host "`nExample commands:" -ForegroundColor Yellow
Write-Host "  'open notepad'"
Write-Host "  'screenshot'"
Write-Host "  'click submit button'"
Write-Host "  'volume up'"
Write-Host "`nSee README.md for full documentation." -ForegroundColor Cyan
