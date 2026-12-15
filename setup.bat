@echo off
setlocal enabledelayedexpansion
echo ============================================================
echo   LogicBloom - Think. Code. Grow. (Windows 11 Setup)
echo ============================================================
echo.

cd /d "%~dp0"

echo [1/6] Checking Python installation...
python --version
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH. Please install Python 3.11+ and try again.
    pause
    exit /b 1
)

echo [2/6] Checking Node.js / npm installation...
call npm --version
if errorlevel 1 (
    echo ERROR: Node.js / npm is not installed or not in PATH. Please install Node.js 18+ and try again.
    pause
    exit /b 1
)

echo [3/6] Setting up Backend Python Virtual Environment...
if not exist "backend\.venv\Scripts\python.exe" (
    python -m venv backend\.venv
    if errorlevel 1 (
        echo ERROR: Failed to create Python virtual environment.
        pause
        exit /b 1
    )
)

echo [4/6] Installing Backend Dependencies...
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install backend Python packages.
    pause
    exit /b 1
)

echo [5/6] Preparing Environment Files and Seeding Database...
if not exist "backend\.env" (
    copy "backend\.env.example" "backend\.env" >nul
    echo Created backend\.env from backend\.env.example
)
if not exist "frontend\.env" (
    copy "frontend\.env.example" "frontend\.env" >nul
    echo Created frontend\.env from frontend\.env.example
)

pushd backend
.venv\Scripts\python.exe -m app.seed.seed_db
if errorlevel 1 (
    popd
    echo ERROR: Database initialization / seeding failed.
    pause
    exit /b 1
)
popd

echo [6/6] Installing Frontend Dependencies...
pushd frontend
call npm install
if errorlevel 1 (
    popd
    echo ERROR: Failed to install frontend Node dependencies.
    pause
    exit /b 1
)
popd

echo.
echo ============================================================
echo   Setup Complete!
echo   Run start_all.bat to launch Backend + Frontend together.
echo ============================================================
pause
