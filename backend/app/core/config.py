from functools import lru_cache
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


FREE_ELIGIBLE_PROVIDERS = ("groq", "gemini", "ollama")
SUPPORTED_PROVIDERS = ("groq", "gemini", "ollama", "openai_compatible")


class Settings(BaseSettings):
    """Application settings loaded from backend/.env."""

    APP_NAME: str = "LogicBloom"
    APP_ENV: str = "development"
    DATABASE_URL: str = "sqlite:///./logicbloom.db"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Secure Code Execution Sandbox
    SANDBOX_MODE: str = "disabled"  # disabled | docker
    SANDBOX_DOCKER_IMAGE: str = "python:3.12-alpine"
    SANDBOX_TIMEOUT_SECONDS: int = 3
    SANDBOX_MEMORY_LIMIT: str = "128m"
    SANDBOX_CPU_LIMIT: str = "0.5"
    SANDBOX_MAX_OUTPUT_BYTES: int = 65536

    # AI Mentor Provider Configuration (Step 1 Foundation)
    AI_ENABLED: bool = True
    AI_PROVIDER: str = "groq"  # groq | gemini | ollama

    # Groq
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = ""
    GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"

    # Google Gemini
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = ""

    # Local Ollama (optional)
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = ""

    # Controlled Fallback
    AI_FALLBACK_ENABLED: bool = True
    AI_FALLBACK_PROVIDER: str = "gemini"

    # Request Configuration
    AI_REQUEST_TIMEOUT: int = 30
    AI_RATE_LIMIT_PER_MINUTE: int = 20

    # Legacy single-provider env fields (kept for backward compatibility with older .env files)
    AI_API_KEY: str = ""
    AI_BASE_URL: str = "https://api.openai.com/v1"
    AI_MODEL: str = ""
    AI_TIMEOUT_SECONDS: Optional[int] = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def effective_timeout(self) -> int:
        if self.AI_TIMEOUT_SECONDS is not None and self.AI_TIMEOUT_SECONDS > 0:
            return self.AI_TIMEOUT_SECONDS
        return max(5, self.AI_REQUEST_TIMEOUT)

    def get_provider_credentials(self, provider: str) -> tuple[str, str]:
        p = (provider or "").strip().lower()
        if p == "groq":
            return (self.GROQ_API_KEY.strip(), self.GROQ_MODEL.strip())
        if p == "gemini":
            key = self.GEMINI_API_KEY.strip() or (
                self.AI_API_KEY.strip() if self.AI_PROVIDER.strip().lower() == "gemini" else ""
            )
            model = self.GEMINI_MODEL.strip() or (
                self.AI_MODEL.strip() if self.AI_PROVIDER.strip().lower() == "gemini" else ""
            )
            return (key, model)
        if p == "ollama":
            return (self.OLLAMA_BASE_URL.strip(), self.OLLAMA_MODEL.strip())
        if p == "openai_compatible":
            return (self.AI_API_KEY.strip(), self.AI_MODEL.strip())
        return ("", "")

    def is_provider_configured(self, provider: str) -> bool:
        p = (provider or "").strip().lower()
        if p not in SUPPORTED_PROVIDERS:
            return False
        secret_or_url, model = self.get_provider_credentials(p)
        return bool(secret_or_url and model)

    @property
    def active_provider_name(self) -> str:
        return (self.AI_PROVIDER or "groq").strip().lower()

    @property
    def active_model_name(self) -> str:
        _, model = self.get_provider_credentials(self.active_provider_name)
        return model

    @property
    def ai_configured(self) -> bool:
        if not self.AI_ENABLED:
            return False
        if self.is_provider_configured(self.active_provider_name):
            return True
        if self.AI_FALLBACK_ENABLED and self.is_provider_configured(self.AI_FALLBACK_PROVIDER):
            fb = (self.AI_FALLBACK_PROVIDER or "").strip().lower()
            if fb in FREE_ELIGIBLE_PROVIDERS:
                return True
        return False


@lru_cache()
def get_settings() -> Settings:
    return Settings()
