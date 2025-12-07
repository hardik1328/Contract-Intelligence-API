@echo off
REM Quick start script for Contract Intelligence API (Windows)

echo.
echo 🚀 Contract Intelligence API - Quick Start
echo ==========================================
echo.

REM Check if .env exists
if not exist ".env" (
    echo 📝 Creating .env file...
    copy .env.example .env
    echo ⚠️  Please set OPENAI_API_KEY in .env
    pause
)

REM Check if venv exists
if not exist "venv\" (
    echo 🔧 Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies
echo 📦 Installing dependencies...
pip install -r requirements.txt

REM Create directories
if not exist "uploads" mkdir uploads
if not exist "vectorstore" mkdir vectorstore

REM Start server
echo.
echo 🚀 Starting API server...
echo 📖 Docs: http://localhost:8000/docs
echo ❤️  Health: http://localhost:8000/healthz
echo.

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

pause
