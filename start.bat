@echo off
REM Voice Assistant — Quick Start
echo ================================
echo Voice Assistant
echo ================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Install from python.org
    pause
    exit /b 1
)

REM Check .env exists
if not exist .env (
    echo WARNING: .env file not found.
    echo Copy .env.example to .env and set your API key.
    echo.
)

REM Check dependencies
echo Checking dependencies...
pip install -r requirements.txt >nul 2>&1
echo.

echo Starting assistant...
echo --------------------------------
python main.py

pause
