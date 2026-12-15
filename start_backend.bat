@echo off
cd /d "%~dp0backend"

if not exist ".venv\Scripts\python.exe" (
    echo ERROR: Backend virtual environment not found. Please run setup.bat first.
    pause
    exit /b 1
)

if not exist ".env" (
    copy ".env.example" ".env" >nul
)

echo Starting LogicBloom FastAPI Backend on http://127.0.0.1:8000 ...
echo API Docs available at http://127.0.0.1:8000/docs
.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
if errorlevel 1 (
    echo ERROR: Backend server stopped unexpectedly.
    pause
    exit /b 1
)
