@echo off
REM Start HoverAI Backend Server (Windows)

cd /d "%~dp0backend"

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies if needed
if not exist "venv\.installed" (
    echo Installing dependencies...
    pip install -r requirements.txt
    type nul > venv\.installed
)

REM Check if Ollama is running
curl -s http://localhost:11434/api/tags >nul 2>&1
if errorlevel 1 (
    echo Warning: Ollama doesn't seem to be running on localhost:11434
    echo Please start Ollama first
    echo.
)

echo Starting HoverAI Backend on http://localhost:3000
echo Press Ctrl+C to stop
echo.

python app.py

