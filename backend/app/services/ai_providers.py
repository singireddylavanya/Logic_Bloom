"""Provider abstraction and controlled fallback manager for LogicBloom AI Mentor."""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Tuple
import httpx

from app.core.config import FREE_ELIGIBLE_PROVIDERS, SUPPORTED_PROVIDERS, Settings

UNCONFIGURED_MESSAGE = (
    "AI Mentor is not configured yet. Add an eligible free-tier AI API key "
    "in the backend environment settings to activate AI features."
)

# Error types eligible for controlled fallback to another free-tier provider
FALLBACK_ELIGIBLE_ERRORS = frozenset(
    {"rate_limited", "quota_exhausted", "timeout", "network_error", "unavailable"}
)


class AIProviderError(Exception):
    """Structured error surfaced cleanly without leaking API secrets."""

    def __init__(self, message: str, status_code: int = 502, error_type: str = "unavailable"):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_type = error_type


class BaseAIProvider(ABC):
    name: str = ""

    @abstractmethod
    def check_config(self, settings: Settings) -> Tuple[bool, str]:
        """Return (is_configured, diagnostic_message) without making network calls."""

    @abstractmethod
    async def generate(self, system_prompt: str, user_prompt: str, settings: Settings) -> str:
        """Send prompt to provider and return plain text response."""

    async def probe_availability(self, settings: Settings) -> Dict[str, Any]:
        """Report local/connection status without falsely claiming remote keys are connected."""
        ok, msg = self.check_config(settings)
        if not ok:
            return {"state": "not_configured", "reachable": False, "message": msg}
        return {
            "state": "configured_untested",
            "reachable": None,
            "message": f"{self.name.capitalize()} credentials are configured (connection not yet tested).",
        }


def _classify_http_error(provider_label: str, status_code: int, body_text: str = "") -> AIProviderError:
    lowered = (body_text or "").lower()
    if status_code in (401, 403):
        return AIProviderError(
            f"Invalid or unauthorized {provider_label} API key. Check your key and account permissions in backend/.env.",
            status_code=502,
            error_type="invalid_key",
        )
    if status_code == 429:
        if any(tok in lowered for tok in ("quota", "exceeded", "insufficient", "billing", "credit")):
            return AIProviderError(
                f"{provider_label} quota exhausted (HTTP 429). Check your free-tier account limits.",
                status_code=429,
                error_type="quota_exhausted",
            )
        return AIProviderError(
            f"{provider_label} rate limit reached (HTTP 429). Please wait a moment and try again.",
            status_code=429,
            error_type="rate_limited",
        )
    if status_code >= 500:
        return AIProviderError(
            f"{provider_label} service is temporarily unavailable (HTTP {status_code}).",
            status_code=503,
            error_type="unavailable",
        )
    return AIProviderError(
        f"{provider_label} rejected the request (HTTP {status_code}). Check your model name and configuration.",
        status_code=502,
        error_type="unavailable",
    )


class GroqProvider(BaseAIProvider):
    name = "groq"

    def check_config(self, settings: Settings) -> Tuple[bool, str]:
        key, model = settings.get_provider_credentials("groq")
        if not key:
            return False, "GROQ_API_KEY is missing in backend/.env."
        if not model:
            return False, "GROQ_MODEL is missing in backend/.env."
        return True, "Groq configuration present."

    async def generate(self, system_prompt: str, user_prompt: str, settings: Settings) -> str:
        ok, msg = self.check_config(settings)
        if not ok:
            raise AIProviderError(msg, status_code=503, error_type="not_configured")

        key, model = settings.get_provider_credentials("groq")
        url = f"{settings.GROQ_BASE_URL.rstrip('/')}/chat/completions"
        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "temperature": 0.4,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        timeout = settings.effective_timeout
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                resp = await client.post(url, headers=headers, json=payload)
                resp.raise_for_status()
                data = resp.json()
        except httpx.TimeoutException:
            raise AIProviderError(f"Groq request timed out after {timeout}s.", 504, "timeout")
        except httpx.ConnectError:
            raise AIProviderError("Could not reach Groq API. Check your network connection.", 503, "network_error")
        except httpx.HTTPStatusError as exc:
            raise _classify_http_error("Groq", exc.response.status_code, exc.response.text)
        except ValueError:
            raise AIProviderError("Groq returned a malformed JSON response.", 502, "malformed_response")
        except Exception as exc:
            raise AIProviderError(f"Groq request failed: {exc}", 502, "unavailable")

        choices = data.get("choices") if isinstance(data, dict) else None
        if not choices or not isinstance(choices, list):
            raise AIProviderError("Groq returned an empty or malformed response.", 502, "malformed_response")
        content = (choices[0].get("message", {}) or {}).get("content")
        if not content or not str(content).strip():
            raise AIProviderError("Groq returned an empty completion.", 502, "empty_response")
        return str(content).strip()


class GeminiProvider(BaseAIProvider):
    name = "gemini"

    def check_config(self, settings: Settings) -> Tuple[bool, str]:
        key, model = settings.get_provider_credentials("gemini")
        if not key:
            return False, "GEMINI_API_KEY is missing in backend/.env."
        if not model:
            return False, "GEMINI_MODEL is missing in backend/.env."
        return True, "Gemini configuration present."

    async def generate(self, system_prompt: str, user_prompt: str, settings: Settings) -> str:
        ok, msg = self.check_config(settings)
        if not ok:
            raise AIProviderError(msg, status_code=503, error_type="not_configured")

        key, model = settings.get_provider_credentials("gemini")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        headers = {
            "x-goog-api-key": key,  # Keep key out of URL query string
            "Content-Type": "application/json",
        }
        payload = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {"temperature": 0.4},
        }
        timeout = settings.effective_timeout
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                resp = await client.post(url, headers=headers, json=payload)
                resp.raise_for_status()
                data = resp.json()
        except httpx.TimeoutException:
            raise AIProviderError(f"Gemini request timed out after {timeout}s.", 504, "timeout")
        except httpx.ConnectError:
            raise AIProviderError("Could not reach Google Gemini API. Check your network connection.", 503, "network_error")
        except httpx.HTTPStatusError as exc:
            raise _classify_http_error("Gemini", exc.response.status_code, exc.response.text)
        except ValueError:
            raise AIProviderError("Gemini returned a malformed JSON response.", 502, "malformed_response")
        except Exception as exc:
            raise AIProviderError(f"Gemini request failed: {exc}", 502, "unavailable")

        candidates = data.get("candidates") if isinstance(data, dict) else None
        if not candidates or not isinstance(candidates, list):
            raise AIProviderError("Gemini returned no response candidates.", 502, "empty_response")
        parts = (candidates[0].get("content", {}) or {}).get("parts") or []
        text = "".join(p.get("text", "") for p in parts if isinstance(p, dict)).strip()
        if not text:
            raise AIProviderError("Gemini returned empty response text.", 502, "empty_response")
        return text


class OllamaProvider(BaseAIProvider):
    name = "ollama"

    def check_config(self, settings: Settings) -> Tuple[bool, str]:
        base_url, model = settings.get_provider_credentials("ollama")
        if not base_url:
            return False, "OLLAMA_BASE_URL is missing in backend/.env."
        if not model:
            return False, "OLLAMA_MODEL is missing in backend/.env."
        return True, "Ollama configuration present."

    async def probe_availability(self, settings: Settings) -> Dict[str, Any]:
        ok, msg = self.check_config(settings)
        if not ok:
            return {"state": "not_configured", "reachable": False, "message": msg}

        base_url, model = settings.get_provider_credentials("ollama")
        tags_url = f"{base_url.rstrip('/')}/api/tags"
        try:
            async with httpx.AsyncClient(timeout=3) as client:
                resp = await client.get(tags_url)
                resp.raise_for_status()
                data = resp.json()
        except Exception:
            return {
                "state": "unavailable",
                "reachable": False,
                "message": f"Ollama server is not reachable at {base_url}. Start Ollama locally to use it.",
            }

        models = [m.get("name", "") for m in (data.get("models") or []) if isinstance(m, dict)]
        model_found = any(m == model or m.split(":")[0] == model for m in models)
        if not model_found:
            return {
                "state": "unavailable",
                "reachable": True,
                "message": (
                    f"Ollama is running at {base_url}, but model '{model}' is not installed locally. "
                    f"Pull it manually with: ollama pull {model}"
                ),
            }
        return {
            "state": "connected",
            "reachable": True,
            "message": f"Ollama is running and model '{model}' is ready.",
        }

    async def generate(self, system_prompt: str, user_prompt: str, settings: Settings) -> str:
        ok, msg = self.check_config(settings)
        if not ok:
            raise AIProviderError(msg, status_code=503, error_type="not_configured")

        probe = await self.probe_availability(settings)
        if not probe.get("reachable") or probe.get("state") != "connected":
            raise AIProviderError(probe["message"], status_code=503, error_type="unavailable")

        base_url, model = settings.get_provider_credentials("ollama")
        chat_url = f"{base_url.rstrip('/')}/api/chat"
        payload = {
            "model": model,
            "stream": False,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        timeout = settings.effective_timeout
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                resp = await client.post(chat_url, json=payload)
                resp.raise_for_status()
                data = resp.json()
        except httpx.TimeoutException:
            raise AIProviderError(f"Ollama request timed out after {timeout}s.", 504, "timeout")
        except httpx.ConnectError:
            raise AIProviderError(f"Could not connect to Ollama at {base_url}.", 503, "network_error")
        except httpx.HTTPStatusError as exc:
            raise _classify_http_error("Ollama", exc.response.status_code, exc.response.text)
        except ValueError:
            raise AIProviderError("Ollama returned a malformed JSON response.", 502, "malformed_response")

        msg_obj = data.get("message") if isinstance(data, dict) else None
        content = (msg_obj or {}).get("content") if isinstance(msg_obj, dict) else None
        if not content or not str(content).strip():
            raise AIProviderError("Ollama returned an empty response.", 502, "empty_response")
        return str(content).strip()


class OpenAICompatibleLegacyProvider(BaseAIProvider):
    """Backward-compatible fallback for older backend/.env files using AI_PROVIDER=openai_compatible."""

    name = "openai_compatible"

    def check_config(self, settings: Settings) -> Tuple[bool, str]:
        key, model = settings.get_provider_credentials("openai_compatible")
        if not key:
            return False, "AI_API_KEY is missing in backend/.env."
        if not model:
            return False, "AI_MODEL is missing in backend/.env."
        return True, "OpenAI-compatible configuration present."

    async def generate(self, system_prompt: str, user_prompt: str, settings: Settings) -> str:
        ok, msg = self.check_config(settings)
        if not ok:
            raise AIProviderError(msg, status_code=503, error_type="not_configured")

        key, model = settings.get_provider_credentials("openai_compatible")
        url = f"{settings.AI_BASE_URL.rstrip('/')}/chat/completions"
        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "temperature": 0.4,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        timeout = settings.effective_timeout
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                resp = await client.post(url, headers=headers, json=payload)
                resp.raise_for_status()
                data = resp.json()
        except httpx.TimeoutException:
            raise AIProviderError(f"AI provider timed out after {timeout}s.", 504, "timeout")
        except httpx.ConnectError:
            raise AIProviderError("Could not connect to AI provider.", 503, "network_error")
        except httpx.HTTPStatusError as exc:
            raise _classify_http_error("AI Provider", exc.response.status_code, exc.response.text)
        except ValueError:
            raise AIProviderError("AI provider returned malformed JSON.", 502, "malformed_response")

        choices = data.get("choices") if isinstance(data, dict) else None
        if not choices or not isinstance(choices, list):
            raise AIProviderError("AI provider returned empty or malformed response.", 502, "malformed_response")
        content = (choices[0].get("message", {}) or {}).get("content")
        if not content or not str(content).strip():
            raise AIProviderError("AI provider returned an empty completion.", 502, "empty_response")
        return str(content).strip()


class AIProviderManager:
    """Coordinates primary AI provider selection and controlled free-tier fallback."""

    _REGISTRY: Dict[str, BaseAIProvider] = {
        "groq": GroqProvider(),
        "gemini": GeminiProvider(),
        "ollama": OllamaProvider(),
        "openai_compatible": OpenAICompatibleLegacyProvider(),
    }
    # Stores non-secret runtime outcome from actual provider requests: {provider: (status, message)}
    _LAST_PROVIDER_STATE: Dict[str, Tuple[str, str]] = {}

    @classmethod
    def reset_runtime_states(cls) -> None:
        cls._LAST_PROVIDER_STATE.clear()

    @classmethod
    def _record_outcome(cls, provider_name: str, state: str, message: str) -> None:
        cls._LAST_PROVIDER_STATE[provider_name] = (state, message)

    @classmethod
    def _map_error_to_status(cls, err: AIProviderError) -> str:
        if err.error_type in ("rate_limited", "quota_exhausted"):
            return "rate_limited"
        if err.error_type == "not_configured":
            return "not_configured"
        return "unavailable"

    @classmethod
    def get_provider(cls, name: str) -> Optional[BaseAIProvider]:
        return cls._REGISTRY.get((name or "").strip().lower())

    @classmethod
    async def generate(
        cls,
        system_prompt: str,
        user_prompt: str,
        settings: Settings,
    ) -> Tuple[str, str]:
        """Generate completion returning (text, provider_used). Enforces controlled fallback."""
        if not settings.AI_ENABLED:
            raise AIProviderError("AI Mentor is currently disabled (AI_ENABLED=false).", 503, "disabled")

        primary_name = settings.active_provider_name
        primary = cls.get_provider(primary_name)
        if not primary:
            raise AIProviderError(
                f"Unsupported AI_PROVIDER '{primary_name}'. Choose one of: groq, gemini, ollama.",
                status_code=400,
                error_type="invalid_provider",
            )

        primary_ok, _ = primary.check_config(settings)
        fallback_name = (settings.AI_FALLBACK_PROVIDER or "").strip().lower()
        fallback = (
            cls.get_provider(fallback_name)
            if settings.AI_FALLBACK_ENABLED and fallback_name in FREE_ELIGIBLE_PROVIDERS and fallback_name != primary_name
            else None
        )
        fallback_ok = bool(fallback and fallback.check_config(settings)[0])

        if not primary_ok and not fallback_ok:
            raise AIProviderError(UNCONFIGURED_MESSAGE, status_code=503, error_type="not_configured")

        if primary_ok:
            try:
                text = await primary.generate(system_prompt, user_prompt, settings)
                cls._record_outcome(primary.name, "connected", f"{primary.name.capitalize()} connected.")
                return text, primary.name
            except AIProviderError as primary_err:
                cls._record_outcome(primary.name, cls._map_error_to_status(primary_err), primary_err.message)
                if primary_err.error_type in FALLBACK_ELIGIBLE_ERRORS and fallback_ok and fallback is not None:
                    try:
                        text = await fallback.generate(system_prompt, user_prompt, settings)
                        cls._record_outcome(fallback.name, "connected", f"{fallback.name.capitalize()} connected via fallback.")
                        return text, fallback.name
                    except AIProviderError as fb_err:
                        cls._record_outcome(fallback.name, cls._map_error_to_status(fb_err), fb_err.message)
                        raise AIProviderError(
                            f"Primary provider ({primary.name}) failed: {primary_err.message} "
                            f"Fallback ({fallback.name}) also failed: {fb_err.message}",
                            status_code=fb_err.status_code,
                            error_type=fb_err.error_type,
                        )
                raise

        # Primary was not configured, but an explicit free fallback is configured
        try:
            text = await fallback.generate(system_prompt, user_prompt, settings)  # type: ignore[union-attr]
            cls._record_outcome(fallback.name, "connected", f"{fallback.name.capitalize()} connected.")  # type: ignore[union-attr]
            return text, fallback.name  # type: ignore[union-attr]
        except AIProviderError as fb_err:
            cls._record_outcome(fallback.name, cls._map_error_to_status(fb_err), fb_err.message)  # type: ignore[union-attr]
            raise

    @classmethod
    async def get_status(cls, settings: Settings, check_ollama: bool = True) -> Dict[str, Any]:
        primary_name = settings.active_provider_name
        fallback_name = (settings.AI_FALLBACK_PROVIDER or "").strip().lower()
        primary = cls.get_provider(primary_name)
        fallback = cls.get_provider(fallback_name) if fallback_name in FREE_ELIGIBLE_PROVIDERS else None

        primary_configured = bool(primary and primary.check_config(settings)[0])
        fallback_configured = bool(
            settings.AI_FALLBACK_ENABLED
            and fallback
            and fallback.name != primary_name
            and fallback.check_config(settings)[0]
        )

        ollama_probe: Optional[Dict[str, Any]] = None
        if check_ollama and (primary_name == "ollama" or (settings.AI_FALLBACK_ENABLED and fallback_name == "ollama")):
            ollama_probe = await cls._REGISTRY["ollama"].probe_availability(settings)

        active = primary_name if primary_configured else fallback_name
        runtime_state = cls._LAST_PROVIDER_STATE.get(active) if active else None

        if not settings.AI_ENABLED:
            state = "disabled"
            message = "AI Mentor is disabled in backend configuration (AI_ENABLED=false)."
        elif not primary and primary_name not in SUPPORTED_PROVIDERS:
            state = "invalid_provider"
            message = f"Invalid AI_PROVIDER '{primary_name}'. Supported providers: groq, gemini, ollama."
        elif not primary_configured and not fallback_configured:
            state = "not_configured"
            message = UNCONFIGURED_MESSAGE
        elif primary_name == "ollama" and ollama_probe is not None:
            state = ollama_probe["state"]
            message = ollama_probe["message"]
        elif runtime_state is not None:
            state, message = runtime_state
        else:
            state = "configured_untested"
            message = f"{active.capitalize()} is configured (awaiting live verification request)."

        return {
            "ai_enabled": settings.AI_ENABLED,
            "ai_configured": settings.ai_configured,
            "ai_provider": primary_name,
            "ai_model": settings.active_model_name,
            "primary_configured": primary_configured,
            "fallback_enabled": settings.AI_FALLBACK_ENABLED,
            "fallback_provider": fallback_name,
            "fallback_configured": fallback_configured,
            "ollama_reachable": ollama_probe.get("reachable") if ollama_probe else None,
            "status": state,
            "message": message,
        }
