"""Mock-based unit and integration tests for Step 1 AI Provider Foundation.

All provider HTTP calls are mocked locally. No real API keys or live external
AI provider requests are used or claimed by these tests.
"""

import asyncio
import json
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List

import httpx
import pytest

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.core.config import Settings  # noqa: E402
from app.main import app  # noqa: E402
from app.services.ai_mentor_service import (  # noqa: E402
    AIMentorError,
    AIMentorService,
    _STUDENT_RATE_BUCKETS,
    _enforce_student_rate_limit,
)
from app.services.ai_providers import (  # noqa: E402
    UNCONFIGURED_MESSAGE,
    AIProviderError,
    AIProviderManager,
    GeminiProvider,
    GroqProvider,
    OllamaProvider,
)


def _make_settings(**overrides: Any) -> Settings:
    """Create isolated Settings without reading backend/.env."""
    defaults: Dict[str, Any] = {
        "AI_ENABLED": True,
        "AI_PROVIDER": "groq",
        "GROQ_API_KEY": "",
        "GROQ_MODEL": "",
        "GEMINI_API_KEY": "",
        "GEMINI_MODEL": "",
        "OLLAMA_BASE_URL": "http://localhost:11434",
        "OLLAMA_MODEL": "",
        "AI_FALLBACK_ENABLED": True,
        "AI_FALLBACK_PROVIDER": "gemini",
        "AI_REQUEST_TIMEOUT": 30,
        "AI_API_KEY": "",
        "AI_MODEL": "",
        "AI_RATE_LIMIT_PER_MINUTE": 20,
    }
    defaults.update(overrides)
    return Settings(_env_file=None, **defaults)


class _MockAsyncClient:
    """Minimal httpx.AsyncClient drop-in that records calls and runs a handler."""

    def __init__(self, handler: Callable[[str, str, Dict[str, Any]], httpx.Response | Exception]):
        self._handler = handler

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False

    async def post(self, url: str, headers: Dict[str, Any] | None = None, json: Dict[str, Any] | None = None):
        result = self._handler("POST", url, {"headers": headers or {}, "json": json or {}})
        if isinstance(result, Exception):
            raise result
        return result

    async def get(self, url: str, headers: Dict[str, Any] | None = None):
        result = self._handler("GET", url, {"headers": headers or {}})
        if isinstance(result, Exception):
            raise result
        return result


def _json_response(status_code: int, body: Any, method: str = "POST", url: str = "https://mock.local") -> httpx.Response:
    req = httpx.Request(method, url)
    return httpx.Response(status_code=status_code, json=body, request=req)


def _text_response(status_code: int, text: str, method: str = "POST", url: str = "https://mock.local") -> httpx.Response:
    req = httpx.Request(method, url)
    return httpx.Response(status_code=status_code, text=text, request=req)


@pytest.fixture(autouse=True)
def _reset_manager_state():
    AIProviderManager.reset_runtime_states()
    _STUDENT_RATE_BUCKETS.clear()
    yield
    AIProviderManager.reset_runtime_states()
    _STUDENT_RATE_BUCKETS.clear()


# ---------------------------------------------------------------------------
# 1. Configuration Tests
# ---------------------------------------------------------------------------


def test_config_no_keys_returns_unconfigured_status():
    cfg = _make_settings()
    status = asyncio.run(AIProviderManager.get_status(cfg, check_ollama=False))

    assert cfg.ai_configured is False
    assert status["ai_enabled"] is True
    assert status["ai_configured"] is False
    assert status["primary_configured"] is False
    assert status["fallback_configured"] is False
    assert status["status"] == "not_configured"
    assert status["message"] == UNCONFIGURED_MESSAGE

    with pytest.raises(AIProviderError) as exc:
        asyncio.run(AIProviderManager.generate("sys", "usr", cfg))
    assert exc.value.error_type == "not_configured"
    assert exc.value.status_code == 503
    assert exc.value.message == UNCONFIGURED_MESSAGE


def test_config_missing_model_name_is_rejected():
    groq_cfg = _make_settings(AI_PROVIDER="groq", GROQ_API_KEY="mock-groq-key", GROQ_MODEL="")
    ok, msg = GroqProvider().check_config(groq_cfg)
    assert ok is False
    assert "GROQ_MODEL" in msg
    assert groq_cfg.ai_configured is False

    gemini_cfg = _make_settings(AI_PROVIDER="gemini", GEMINI_API_KEY="mock-gem-key", GEMINI_MODEL="")
    ok_g, msg_g = GeminiProvider().check_config(gemini_cfg)
    assert ok_g is False
    assert "GEMINI_MODEL" in msg_g

    ollama_cfg = _make_settings(AI_PROVIDER="ollama", OLLAMA_MODEL="")
    ok_o, msg_o = OllamaProvider().check_config(ollama_cfg)
    assert ok_o is False
    assert "OLLAMA_MODEL" in msg_o


def test_config_invalid_provider_name():
    cfg = _make_settings(AI_PROVIDER="unknown_provider", AI_FALLBACK_ENABLED=False)
    status = asyncio.run(AIProviderManager.get_status(cfg, check_ollama=False))
    assert status["status"] == "invalid_provider"

    with pytest.raises(AIProviderError) as exc:
        asyncio.run(AIProviderManager.generate("sys", "usr", cfg))
    assert exc.value.error_type == "invalid_provider"
    assert exc.value.status_code == 400


def test_config_ai_disabled():
    cfg = _make_settings(
        AI_ENABLED=False,
        AI_PROVIDER="groq",
        GROQ_API_KEY="mock-key",
        GROQ_MODEL="llama-3.3-70b-versatile",
    )
    status = asyncio.run(AIProviderManager.get_status(cfg, check_ollama=False))
    assert status["ai_enabled"] is False
    assert status["status"] == "disabled"
    assert cfg.ai_configured is False

    with pytest.raises(AIProviderError) as exc:
        asyncio.run(AIProviderManager.generate("sys", "usr", cfg))
    assert exc.value.error_type == "disabled"
    assert exc.value.status_code == 503


def test_config_key_present_never_claims_connected_without_live_test():
    cfg = _make_settings(
        AI_PROVIDER="groq",
        GROQ_API_KEY="mock-key",
        GROQ_MODEL="llama-3.3-70b-versatile",
    )
    status = asyncio.run(AIProviderManager.get_status(cfg, check_ollama=False))
    assert status["primary_configured"] is True
    assert status["status"] == "configured_untested"
    assert status["status"] != "connected"


# ---------------------------------------------------------------------------
# 2. Provider Handling (Mocked HTTP Calls)
# ---------------------------------------------------------------------------


def test_groq_provider_mock_success_and_payload(monkeypatch):
    captured: Dict[str, Any] = {}

    def handler(method: str, url: str, kwargs: Dict[str, Any]):
        captured["url"] = url
        captured["headers"] = kwargs["headers"]
        captured["json"] = kwargs["json"]
        return _json_response(
            200,
            {"choices": [{"message": {"content": "Think about what loop condition stops at n."}}]},
            url=url,
        )

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: _MockAsyncClient(handler))
    cfg = _make_settings(
        AI_PROVIDER="groq",
        GROQ_API_KEY="dummy-groq-secret",
        GROQ_MODEL="llama-3.3-70b-versatile",
        AI_FALLBACK_ENABLED=False,
    )
    text, used = asyncio.run(AIProviderManager.generate("System prompt", "User prompt", cfg))
    assert used == "groq"
    assert "loop condition" in text
    assert captured["url"].endswith("/chat/completions")
    assert captured["headers"]["Authorization"] == "Bearer dummy-groq-secret"
    assert captured["json"]["model"] == "llama-3.3-70b-versatile"

    status = asyncio.run(AIProviderManager.get_status(cfg, check_ollama=False))
    assert status["status"] == "connected"


def test_gemini_provider_mock_success_keeps_key_in_header(monkeypatch):
    captured: Dict[str, Any] = {}

    def handler(method: str, url: str, kwargs: Dict[str, Any]):
        captured["url"] = url
        captured["headers"] = kwargs["headers"]
        captured["json"] = kwargs["json"]
        return _json_response(
            200,
            {"candidates": [{"content": {"parts": [{"text": "Start by tracing a sample input by hand."}]}}]},
            url=url,
        )

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: _MockAsyncClient(handler))
    cfg = _make_settings(
        AI_PROVIDER="gemini",
        GEMINI_API_KEY="dummy-gemini-secret",
        GEMINI_MODEL="gemini-2.5-flash",
        AI_FALLBACK_ENABLED=False,
    )
    text, used = asyncio.run(AIProviderManager.generate("Be patient", "Help me understand", cfg))
    assert used == "gemini"
    assert "sample input" in text
    assert "dummy-gemini-secret" not in captured["url"]
    assert captured["headers"]["x-goog-api-key"] == "dummy-gemini-secret"
    assert "gemini-2.5-flash:generateContent" in captured["url"]


def test_ollama_unavailable_and_missing_model_no_auto_pull(monkeypatch):
    calls: List[str] = []

    def unreachable_handler(method: str, url: str, kwargs: Dict[str, Any]):
        calls.append(f"{method} {url}")
        return httpx.ConnectError("Connection refused", request=httpx.Request(method, url))

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: _MockAsyncClient(unreachable_handler))
    cfg = _make_settings(AI_PROVIDER="ollama", OLLAMA_MODEL="qwen2.5-coder:7b", AI_FALLBACK_ENABLED=False)

    status = asyncio.run(AIProviderManager.get_status(cfg, check_ollama=True))
    assert status["ollama_reachable"] is False
    assert status["status"] == "unavailable"

    with pytest.raises(AIProviderError) as exc:
        asyncio.run(AIProviderManager.generate("sys", "usr", cfg))
    assert exc.value.error_type == "unavailable"
    assert not any("pull" in c for c in calls)

    # Now reachable, but requested model is not installed locally -> must NOT pull
    calls.clear()

    def missing_model_handler(method: str, url: str, kwargs: Dict[str, Any]):
        calls.append(f"{method} {url}")
        return _json_response(200, {"models": [{"name": "llama3.2:latest"}]}, method="GET", url=url)

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: _MockAsyncClient(missing_model_handler))
    status2 = asyncio.run(AIProviderManager.get_status(cfg, check_ollama=True))
    assert status2["ollama_reachable"] is True
    assert status2["status"] == "unavailable"
    assert "ollama pull" in status2["message"]

    with pytest.raises(AIProviderError):
        asyncio.run(AIProviderManager.generate("sys", "usr", cfg))
    assert all("/api/pull" not in c and "/api/chat" not in c for c in calls)


def test_ollama_mock_success(monkeypatch):
    def handler(method: str, url: str, kwargs: Dict[str, Any]):
        if url.endswith("/api/tags"):
            return _json_response(200, {"models": [{"name": "qwen2.5-coder:7b"}]}, method="GET", url=url)
        return _json_response(200, {"message": {"content": "Check edge cases for empty lists."}}, url=url)

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: _MockAsyncClient(handler))
    cfg = _make_settings(AI_PROVIDER="ollama", OLLAMA_MODEL="qwen2.5-coder:7b", AI_FALLBACK_ENABLED=False)

    status = asyncio.run(AIProviderManager.get_status(cfg, check_ollama=True))
    assert status["ollama_reachable"] is True
    assert status["status"] == "connected"

    text, used = asyncio.run(AIProviderManager.generate("sys", "usr", cfg))
    assert used == "ollama"
    assert "empty lists" in text


@pytest.mark.parametrize(
    "exc_or_resp,expected_type,expected_http",
    [
        (httpx.ReadTimeout("timed out"), "timeout", 504),
        (httpx.ConnectError("dns fail"), "network_error", 503),
        (_text_response(429, "Too many requests"), "rate_limited", 429),
        (_text_response(429, "You exceeded your current quota"), "quota_exhausted", 429),
        (_text_response(401, "Invalid API key sk-secret-should-not-leak"), "invalid_key", 502),
        (_json_response(200, {"choices": [{"message": {"content": "   "}}]}), "empty_response", 502),
        (_text_response(200, "not-valid-json{{{"), "malformed_response", 502),
        (_json_response(200, {"unexpected": []}), "malformed_response", 502),
    ],
)
def test_provider_error_classification_and_no_secret_leak(monkeypatch, exc_or_resp, expected_type, expected_http):
    def handler(method: str, url: str, kwargs: Dict[str, Any]):
        return exc_or_resp

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: _MockAsyncClient(handler))
    cfg = _make_settings(
        AI_PROVIDER="groq",
        GROQ_API_KEY="mock-super-secret-value",
        GROQ_MODEL="llama-3.3-70b-versatile",
        AI_FALLBACK_ENABLED=False,
    )
    with pytest.raises(AIProviderError) as exc:
        asyncio.run(AIProviderManager.generate("sys", "usr", cfg))
    assert exc.value.error_type == expected_type
    assert exc.value.status_code == expected_http
    assert "mock-super-secret-value" not in exc.value.message

    if expected_type in ("rate_limited", "quota_exhausted"):
        status = asyncio.run(AIProviderManager.get_status(cfg, check_ollama=False))
        assert status["status"] == "rate_limited"
    elif expected_type in ("invalid_key", "network_error", "timeout"):
        status = asyncio.run(AIProviderManager.get_status(cfg, check_ollama=False))
        assert status["status"] == "unavailable"


# ---------------------------------------------------------------------------
# 3. Controlled Fallback Rules
# ---------------------------------------------------------------------------


def test_controlled_fallback_on_rate_limit_calls_explicit_gemini(monkeypatch):
    called_urls: List[str] = []

    def handler(method: str, url: str, kwargs: Dict[str, Any]):
        called_urls.append(url)
        if "groq.com" in url:
            return _text_response(429, "Rate limit exceeded", url=url)
        return _json_response(
            200,
            {"candidates": [{"content": {"parts": [{"text": "Fallback guidance from Gemini."}]}}]},
            url=url,
        )

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: _MockAsyncClient(handler))
    cfg = _make_settings(
        AI_PROVIDER="groq",
        GROQ_API_KEY="mock-groq",
        GROQ_MODEL="llama-3.3-70b-versatile",
        AI_FALLBACK_ENABLED=True,
        AI_FALLBACK_PROVIDER="gemini",
        GEMINI_API_KEY="mock-gemini",
        GEMINI_MODEL="gemini-2.5-flash",
    )
    text, used = asyncio.run(AIProviderManager.generate("sys", "usr", cfg))
    assert used == "gemini"
    assert "Fallback guidance" in text
    assert len(called_urls) == 2


def test_fallback_disabled_does_not_call_secondary(monkeypatch):
    called_urls: List[str] = []

    def handler(method: str, url: str, kwargs: Dict[str, Any]):
        called_urls.append(url)
        return _text_response(429, "Rate limit", url=url)

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: _MockAsyncClient(handler))
    cfg = _make_settings(
        AI_PROVIDER="groq",
        GROQ_API_KEY="mock-groq",
        GROQ_MODEL="llama-3.3-70b-versatile",
        AI_FALLBACK_ENABLED=False,
        AI_FALLBACK_PROVIDER="gemini",
        GEMINI_API_KEY="mock-gemini",
        GEMINI_MODEL="gemini-2.5-flash",
    )
    with pytest.raises(AIProviderError) as exc:
        asyncio.run(AIProviderManager.generate("sys", "usr", cfg))
    assert exc.value.error_type == "rate_limited"
    assert len(called_urls) == 1


def test_fallback_never_uses_unconfigured_or_paid_provider(monkeypatch):
    called_urls: List[str] = []

    def handler(method: str, url: str, kwargs: Dict[str, Any]):
        called_urls.append(url)
        return _text_response(429, "Quota exceeded", url=url)

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: _MockAsyncClient(handler))
    cfg = _make_settings(
        AI_PROVIDER="groq",
        GROQ_API_KEY="mock-groq",
        GROQ_MODEL="llama-3.3-70b-versatile",
        AI_FALLBACK_ENABLED=True,
        AI_FALLBACK_PROVIDER="openai_compatible",
        AI_API_KEY="paid-key-must-be-ignored-for-fallback",
        AI_MODEL="gpt-4o-mini",
    )
    with pytest.raises(AIProviderError) as exc:
        asyncio.run(AIProviderManager.generate("sys", "usr", cfg))
    assert exc.value.error_type == "quota_exhausted"
    assert len(called_urls) == 1


def test_invalid_key_does_not_silently_fallback(monkeypatch):
    called_urls: List[str] = []

    def handler(method: str, url: str, kwargs: Dict[str, Any]):
        called_urls.append(url)
        return _text_response(401, "Unauthorized", url=url)

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: _MockAsyncClient(handler))
    cfg = _make_settings(
        AI_PROVIDER="groq",
        GROQ_API_KEY="bad-key",
        GROQ_MODEL="llama-3.3-70b-versatile",
        AI_FALLBACK_ENABLED=True,
        AI_FALLBACK_PROVIDER="gemini",
        GEMINI_API_KEY="mock-gemini",
        GEMINI_MODEL="gemini-2.5-flash",
    )
    with pytest.raises(AIProviderError) as exc:
        asyncio.run(AIProviderManager.generate("sys", "usr", cfg))
    assert exc.value.error_type == "invalid_key"
    assert len(called_urls) == 1


def test_all_providers_failing_reports_both(monkeypatch):
    def handler(method: str, url: str, kwargs: Dict[str, Any]):
        if "groq.com" in url:
            return _text_response(429, "Groq quota exceeded", url=url)
        return httpx.ReadTimeout("Gemini timeout")

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: _MockAsyncClient(handler))
    cfg = _make_settings(
        AI_PROVIDER="groq",
        GROQ_API_KEY="mock-groq",
        GROQ_MODEL="llama-3.3-70b-versatile",
        AI_FALLBACK_ENABLED=True,
        AI_FALLBACK_PROVIDER="gemini",
        GEMINI_API_KEY="mock-gemini",
        GEMINI_MODEL="gemini-2.5-flash",
    )
    with pytest.raises(AIProviderError) as exc:
        asyncio.run(AIProviderManager.generate("sys", "usr", cfg))
    assert "Primary provider (groq) failed" in exc.value.message
    assert "Fallback (gemini) also failed" in exc.value.message


# ---------------------------------------------------------------------------
# 4. Security & Status Endpoint Integration
# ---------------------------------------------------------------------------


def test_hidden_test_cases_never_sent_to_provider_context():
    class _StubTopic:
        title = "Python Fundamentals"

    class _StubTestCase:
        is_hidden = True
        input_data = "SECRET_HIDDEN_INPUT"
        expected_output = "SECRET_HIDDEN_OUTPUT"

    class _StubProblem:
        question_code = "PY-01"
        title = "Sum Two Numbers"
        topic = _StubTopic()
        difficulty = "Basic"
        description = "Read two integers and print their sum."
        input_format = "Two space-separated integers"
        output_format = "Single integer"
        constraints = "1 <= a, b <= 100"
        sample_input = "2 3"
        sample_output = "5"
        related_concepts = ["Variables", "Input"]
        test_cases = [_StubTestCase()]

    context = AIMentorService._build_problem_context(_StubProblem(), "print(0)")
    assert "Sum Two Numbers" in context
    assert "SECRET_HIDDEN_INPUT" not in context
    assert "SECRET_HIDDEN_OUTPUT" not in context


def test_student_rate_limit_enforced():
    _enforce_student_rate_limit(student_id=999, limit_per_minute=2)
    _enforce_student_rate_limit(student_id=999, limit_per_minute=2)
    with pytest.raises(AIMentorError) as exc:
        _enforce_student_rate_limit(student_id=999, limit_per_minute=2)
    assert exc.value.status_code == 429
    assert exc.value.error_type == "rate_limited"


def test_ai_status_endpoint_without_keys():
    from fastapi.testclient import TestClient

    client = TestClient(app)
    res = client.get("/api/ai/status")
    assert res.status_code == 200
    body = res.json()
    for required_key in (
        "ai_enabled",
        "ai_configured",
        "ai_provider",
        "ai_model",
        "primary_configured",
        "fallback_enabled",
        "fallback_provider",
        "fallback_configured",
        "status",
        "message",
    ):
        assert required_key in body
    assert body["ai_configured"] is False
    assert body["status"] == "not_configured"
