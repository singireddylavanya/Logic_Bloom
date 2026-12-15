# LogicBloom V2 — AI Mentor Setup Guide

This guide explains how to configure, verify, and troubleshoot the AI Mentor backend integration for **LogicBloom V2** using free-tier AI providers (**Groq**, **Google Gemini**, or local **Ollama**).

> **Important:** Do not commit `backend/.env` or share API keys in screenshots, chat messages, or source files. `backend/.env` is already excluded by `.gitignore`.

---

## 1. AI Architecture Overview

All AI requests flow strictly from the React frontend through authenticated FastAPI backend endpoints:

```
Frontend (AIMentorPanel.jsx)
   │  Bearer Token + problem_id + editor code
   ▼
FastAPI Router (backend/app/api/ai.py)
   │  Auth verification + HintHistory persistence + per-student rate limit
   ▼
AIMentorService (backend/app/services/ai_mentor_service.py)
   │  3-hint guardrails + complete-solution lock + code-leakage filter
   ▼
AIProviderManager (backend/app/services/ai_providers.py)
   ├── Primary Provider  (AI_PROVIDER: groq | gemini | ollama)
   └── Controlled Fallback (AI_FALLBACK_PROVIDER, only when explicitly configured)
```

Key guarantees:
- API keys live **only** inside `backend/.env`.
- The frontend never receives or stores provider keys.
- Hidden test cases are never included in prompts sent to external AI providers.
- AI Mentor actions never overwrite or insert code into the Monaco editor automatically.
- If no provider keys are configured, the platform runs normally and displays a clear configuration notice.

---

## 2. Groq API Key Setup (Primary Free-Tier Provider)

1. Sign in at the Groq Console: `https://console.groq.com`
2. Open **API Keys** and create a new API key.
3. Review Groq's free-tier rate limits and available models in the Groq documentation: `https://console.groq.com/docs/quickstart`
4. Copy your key safely (you will place it in `backend/.env` during Step 2).
5. Choose a valid model name from your Groq Console (for example, `llama-3.3-70b-versatile`).

---

## 3. Google Gemini API Key Setup (Secondary Free-Tier Provider)

1. Sign in to Google AI Studio: `https://aistudio.google.com/`
2. Open **Get API key** and create an API key in a free-tier eligible project.
3. Review Google Gemini API docs and free-tier quotas: `https://ai.google.dev/gemini-api/docs`
4. Choose a valid Gemini model supported on your tier (for example, `gemini-2.5-flash`).
5. LogicBloom sends the Gemini key via the `x-goog-api-key` HTTP header rather than placing it inside URL query strings.

---

## 4. Optional Local Ollama Setup (No Cloud Key Required)

Ollama runs models locally on your machine with zero external API keys:

1. Download and install Ollama from `https://ollama.com/`
2. Open Windows Command Prompt (`cmd`) and start or verify Ollama, then pull a model manually (LogicBloom never downloads models automatically):

```cmd
ollama pull qwen2.5-coder:7b
ollama list
```

3. Verify Ollama's local server responds at `http://localhost:11434`:

```cmd
curl http://localhost:11434/api/tags
```

4. In `backend/.env`, set:
```env
AI_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5-coder:7b
```

---

## 5. Environment Variable Explanations

Refer to `backend/.env.example`:

| Variable | Default / Example | Description |
| :--- | :--- | :--- |
| `AI_ENABLED` | `true` | Master toggle (`true` or `false`). Setting `false` disables all AI endpoints cleanly. |
| `AI_PROVIDER` | `groq` | Primary provider: `groq`, `gemini`, or `ollama`. |
| `GROQ_API_KEY` | *(empty)* | Secret API key for Groq. Leave blank if unused. |
| `GROQ_MODEL` | *(empty)* | Model ID for Groq (e.g. `llama-3.3-70b-versatile`). Required when using Groq. |
| `GEMINI_API_KEY` | *(empty)* | Secret API key for Google Gemini. Leave blank if unused. |
| `GEMINI_MODEL` | *(empty)* | Gemini model ID (e.g. `gemini-2.5-flash`). Required when using Gemini. |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Base URL for local Ollama server. |
| `OLLAMA_MODEL` | *(empty)* | Installed Ollama model name (e.g. `qwen2.5-coder:7b`). |
| `AI_FALLBACK_ENABLED` | `true` | Enables one controlled retry using `AI_FALLBACK_PROVIDER` on temporary/quota failures. |
| `AI_FALLBACK_PROVIDER` | `gemini` | Secondary free-tier provider (`groq`, `gemini`, or `ollama`). Ignored if unconfigured. |
| `AI_REQUEST_TIMEOUT` | `30` | HTTP request timeout in seconds (`5`–`120`). |
| `AI_RATE_LIMIT_PER_MINUTE` | `20` | Per-student AI request limit per minute inside LogicBloom. |

---

## 6. Provider Selection

`AI_PROVIDER` decides which provider handles AI Mentor requests first:

- `AI_PROVIDER=groq`: Requires both `GROQ_API_KEY` and `GROQ_MODEL`.
- `AI_PROVIDER=gemini`: Requires both `GEMINI_API_KEY` and `GEMINI_MODEL`.
- `AI_PROVIDER=ollama`: Requires `OLLAMA_BASE_URL` and an installed `OLLAMA_MODEL`.

If `AI_PROVIDER` points to an unsupported value, `/api/ai/status` reports `invalid_provider` and requests return HTTP `400`.

---

## 7. Fallback Configuration

Controlled fallback works according to these strict rules:

1. LogicBloom calls the primary provider (`AI_PROVIDER`) first.
2. Fallback runs **only** if `AI_FALLBACK_ENABLED=true`, `AI_FALLBACK_PROVIDER` is one of `groq`, `gemini`, or `ollama` (not a paid provider), and `AI_FALLBACK_PROVIDER` has valid credentials configured.
3. Fallback triggers **only** on eligible errors: `rate_limited`, `quota_exhausted`, `timeout`, `network_error`, or `unavailable`.
4. Invalid API key errors (`401`/`403`) do **not** silently fall back—they fail immediately so you know your key needs fixing.
5. Each request performs at most **one** primary attempt and **one** fallback attempt (no infinite retry loops).

---

## 8. How to Add API Keys in Step 2

When you are ready to connect a live provider in Step 2:

1. Open `d:\Logic Bloom-V2\backend\.env` in VS Code (create it from `backend/.env.example` if missing).
2. Add your chosen provider key and model name (never commit `.env`):

Example for Groq primary + Gemini fallback:
```env
AI_ENABLED=true
AI_PROVIDER=groq

GROQ_API_KEY=your_actual_groq_key_here
GROQ_MODEL=llama-3.3-70b-versatile

GEMINI_API_KEY=your_actual_gemini_key_here
GEMINI_MODEL=gemini-2.5-flash

AI_FALLBACK_ENABLED=true
AI_FALLBACK_PROVIDER=gemini
AI_REQUEST_TIMEOUT=30
```

3. Save `backend/.env` and restart the backend server.

---

## 9. How to Restart the Backend (Windows CMD)

Stop any running backend terminal (`Ctrl+C`), then run in **Windows Command Prompt (`cmd`)**:

```cmd
cd /d "d:\Logic Bloom-V2\backend"
.venv\Scripts\activate.bat
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Or run the project script from `d:\Logic Bloom-V2`:

```cmd
start_backend.bat
```

---

## 10. How to Test the Provider Connection

1. **Check Status Endpoint (CMD):**

```cmd
curl http://127.0.0.1:8000/api/ai/status
```

Expected states returned in `status`:
- `not_configured`: No active provider credentials exist yet.
- `configured_untested`: Credentials exist, awaiting a real request (LogicBloom never reports `connected` solely because a key string exists).
- `connected`: A live AI Mentor request succeeded (or Ollama responded on `/api/tags` with the configured model installed).
- `rate_limited`: Last request hit HTTP 429 rate limit or quota exhaustion.
- `unavailable`: Last request failed with invalid key, network error, timeout, or unreachable Ollama server.
- `disabled`: `AI_ENABLED=false`.

2. **Test inside LogicBloom UI:**
- Open the frontend (`http://127.0.0.1:5173`), log in, open any coding problem, and check the status badge in the **LogicBloom AI Mentor** panel.
- Click **Understand Problem** or **Get Hint (1/3)**. Note that live connectivity is verified only after an actual request succeeds.

3. **Run Offline Mock Tests (No API keys needed):**

```cmd
cd /d "d:\Logic Bloom-V2\backend"
.venv\Scripts\python.exe -m pytest tests/test_ai_providers.py -v
```

---

## 11. Common Errors

| Symptom / Status | Cause | Fix |
| :--- | :--- | :--- |
| `AI Mentor is not configured yet...` | Both primary and fallback keys/models are empty in `backend/.env`. | Add `GROQ_API_KEY` + `GROQ_MODEL` (or `GEMINI_*` / `OLLAMA_*`) and restart backend. |
| HTTP 502 / `Invalid or unauthorized ... API key` | Key is revoked, mistyped, or has trailing spaces. | Re-copy key from provider console into `backend/.env`, remove quotes/spaces, restart backend. |
| HTTP 429 / `rate_limited` or `quota_exhausted` | Provider free-tier RPM/TPM or daily quota reached. | Wait a moment, configure `AI_FALLBACK_PROVIDER`, or switch to local Ollama. |
| `Ollama server is not reachable` | Ollama desktop service is not running. | Start Ollama (`ollama serve`), verify `curl http://localhost:11434/api/tags`. |
| `model '...' is not installed locally` | `OLLAMA_MODEL` hasn't been pulled. | Run `ollama pull <model_name>` in CMD. |
| HTTP 504 / `timed out` | Slow network or large model taking over 30s. | Increase `AI_REQUEST_TIMEOUT=60` in `backend/.env`. |

---

## 12. Free-Tier Limitations

- Free-tier cloud APIs (Groq, Gemini) enforce strict requests-per-minute, tokens-per-minute, and daily limits, and terms/quotas vary by account and region.
- Free quotas are not guaranteed to be unlimited or permanently free.
- Keep `AI_RATE_LIMIT_PER_MINUTE` enabled so one student session cannot exhaust shared quotas.

---

## 13. Security Precautions

- Never place API keys inside `frontend/`, React state, Vite `VITE_*` variables, or git commits.
- Never log `GROQ_API_KEY`, `GEMINI_API_KEY`, or HTTP `Authorization` / `x-goog-api-key` headers.
- AI Mentor prompts only receive problem descriptions, sample inputs/outputs, and the student's current editor code—**never** hidden test cases or other users' data.
- Keep `SANDBOX_MODE=docker` unchanged so AI-discussed or user-written code executes only inside isolated Docker containers.
