# LogicBloom — Think. Code. Grow.

A full-stack Python learning and logic-building platform built with **React, Vite, Tailwind CSS, Monaco Editor, FastAPI, Pydantic, SQLAlchemy, and SQLite**.

## Core Features

- **Authentication & Per-User Data Isolation**: Dedicated Login & Sign Up pages with PBKDF2-HMAC-SHA256 password hashing, Bearer token sessions (`user_sessions`), Remember Me persistence, Forgot/Reset Password flow, Logout, and strictly user-scoped progress, submissions, results, profiles, and AI Mentor hint history.
- **10-Topic Structured Curriculum (18 Sections per Topic)**: From Python Fundamentals to DSA Problem Solving, covering Introduction & Definition, Why Needed, Internal Working, Subtopics, Types & Classifications, Syntax, Line-by-Line Explanation, Basic/Intermediate/Advanced Examples, Dry Run, Real-World Applications, Comparisons, Common Mistakes, Syntax/Runtime Errors, Interview Questions, Knowledge Check, and Practice Questions.
- **455 Validated Unique Coding Problems**:
  - Python Fundamentals (30: 15 Basic, 10 Intermediate, 5 Advanced)
  - Conditional Statements (40: 15 Basic, 15 Intermediate, 10 Advanced)
  - Loops and Patterns (50: 20 Basic, 20 Intermediate, 10 Advanced)
  - Strings (50: 15 Basic, 20 Intermediate, 15 Advanced)
  - Lists, Tuples and Sets (50: 20 Basic, 20 Intermediate, 10 Advanced)
  - Dictionaries (45: 15 Basic, 20 Intermediate, 10 Advanced)
  - Functions and Recursion (50: 15 Basic, 20 Intermediate, 15 Advanced)
  - Advanced Python (35: 10 Basic, 15 Intermediate, 10 Advanced)
  - Searching and Sorting (40: 10 Basic, 15 Intermediate, 15 Advanced)
  - DSA Problem Solving (65: 15 Basic, 25 Intermediate, 25 Advanced)
- **Topic-Specific Practice & Persistent Workspace**: Filter by difficulty or search within a topic; URL-persisted coding workspace with Monaco Editor, font controls, Reset Code, and problem navigation.
- **Backend-Enforced AI Mentor (Three-Hint System)**: Supports `Understand Problem`, `Explain Theory`, `Get Hint (1/3 -> 3/3)`, `Build Logic`, `Explain My Code`, `Debug My Code`, `Analyze Failed Test Cases`, and `Show Complete Solution` (strictly locked until 3 hints are used; never fabricates responses if `AI_API_KEY` is missing).
- **Secure Code Execution Sandbox**: Uses isolated Docker containers (`--network=none`, `--read-only`, memory/CPU/PID/timeout/output limits). When Docker is not configured (`SANDBOX_MODE=disabled`), execution is safely disabled with clear setup instructions—never falling back to unsafe `exec()`.
- **Real Database Analytics**: Dashboard, Results, Progress, and Profile pages backed by SQLite.

---

## Windows 11 Setup (CMD / VS Code)

### Option A: One-Step Automated Setup & Launch

1. Double-click or run in **CMD** from `LogicBloom-V2`:
   ```cmd
   setup.bat
   start_all.bat
   ```

### Option B: Manual Windows CMD Commands

#### 1. Backend Setup
```cmd
cd backend
python -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt
copy .env.example .env
python -m app.seed.seed_db
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

#### 2. Frontend Setup (in a second CMD window)
```cmd
cd frontend
npm install
copy .env.example .env
npm run dev
```

---

## Local URLs

- **Frontend App**: http://localhost:5173
- **Backend API**: http://127.0.0.1:8000
- **Interactive API Docs (Swagger)**: http://127.0.0.1:8000/docs
- **Health Check**: http://127.0.0.1:8000/api/health

---

## Configuration (API Keys & Secure Sandbox)

### 1. AI Mentor Configuration (`backend/.env`)
```env
AI_PROVIDER=openai_compatible
AI_API_KEY=your_api_key_here
AI_BASE_URL=https://api.openai.com/v1
AI_MODEL=gpt-4o-mini
```
For Google Gemini REST API:
```env
AI_PROVIDER=gemini
AI_API_KEY=your_gemini_api_key
AI_MODEL=gemini-2.0-flash
```

### 2. Secure Code Execution Sandbox (`backend/.env`)
Install and start **Docker Desktop**, pull `python:3.12-alpine`:
```cmd
docker pull python:3.12-alpine
```
Then set in `backend/.env`:
```env
SANDBOX_MODE=docker
```
If `SANDBOX_MODE=disabled` or Docker is not running, execution buttons safely return a configuration message without running untrusted code on the host.

---

## Troubleshooting

- **PowerShell `npm.ps1` execution policy error**: Use Windows Command Prompt (`cmd`), the `.bat` scripts, or `npm.cmd` in PowerShell.
- **Port 8000 or 5173 already in use**: Close any older server instances or change the port in `start_backend.bat` / `frontend/vite.config.js`.
- **Re-seeding the database**: Run `backend\.venv\Scripts\python.exe -m app.seed.seed_db` from `backend\`.
