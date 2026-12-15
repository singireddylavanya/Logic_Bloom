@echo off
cd /d "%~dp0frontend"

if not exist "node_modules" (
    echo ERROR: frontend\node_modules not found. Please run setup.bat first.
    pause
    exit /b 1
)

if not exist ".env" (
    copy ".env.example" ".env" >nul
)

echo Starting LogicBloom Vite Frontend on http://localhost:5173 ...
call npm run dev
if errorlevel 1 (
    echo ERROR: Frontend dev server stopped unexpectedly.
    pause
    exit /b 1
)
