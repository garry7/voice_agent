@echo off
REM Voice Screen Agent - Windows Batch Setup (Alternative)
REM Run as Administrator: setup.bat

echo === Voice Agent Setup for Windows ===
echo.

REM Check Python
echo [1/5] Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found! Install from python.org
    pause
    exit /b 1
)
echo Python found.
echo.

REM Install dependencies
echo [2/5] Installing Python dependencies...
pip install -r requirements.txt
echo Dependencies installed.
echo.

REM Download VOSK model
echo [3/5] Downloading VOSK speech model...
if not exist models mkdir models
if not exist "models\vosk-model-small-en-us-0.15\am\" (
    echo Downloading...
    powershell -Command "Invoke-WebRequest -Uri 'https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip' -OutFile 'vosk-model.zip'"
    echo Extracting...
    powershell -Command "Expand-Archive -Path 'vosk-model.zip' -DestinationPath 'models' -Force"
    del vosk-model.zip
    echo VOSK model installed.
) else (
    echo VOSK model already exists.
)
echo.

REM Tesseract check
echo [4/5] Checking Tesseract OCR...
where tesseract >nul 2>&1
if errorlevel 1 (
    echo WARNING: Tesseract not in PATH.
    echo Install from: https://github.com/UB-Mannheim/tesseract/wiki
    echo After install, restart script.
) else (
    echo Tesseract found.
)
echo.

echo [5/5] Setup complete!
echo.
echo Next steps:
echo   1. Run: python voice_screen_agent.py
echo   2. Hold SPACE and speak
echo   3. Press CTRL+Q to exit
echo.
pause
