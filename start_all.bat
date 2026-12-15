@echo off
cd /d "%~dp0"

echo Launching LogicBloom Backend and Frontend in separate windows...
start "LogicBloom Backend (FastAPI)" cmd /k "call "%~dp0start_backend.bat""
timeout /t 2 /nobreak >nul
start "LogicBloom Frontend (Vite)" cmd /k "call "%~dp0start_frontend.bat""

echo.
echo Backend URL:  http://127.0.0.1:8000
echo API Docs URL: http://127.0.0.1:8000/docs
echo Frontend URL: http://localhost:5173
