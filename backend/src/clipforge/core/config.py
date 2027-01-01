from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[4]
DATA_DIR = PROJECT_ROOT / "data"


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    # Application
    app_name: str = "ClipForge AI"
    app_version: str = "0.1.0"
    environment: str = "development"
    debug: bool = True
    log_level: str = "INFO"

    # Database
    database_url: str = (
        f"sqlite+aiosqlite:///{(DATA_DIR / 'clipforge.db').as_posix()}"
    )

    # Local LLM provider: Ollama
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen3.5:2b"
    ollama_timeout_seconds: int = 180

    # Cloud LLM provider: Groq
    groq_enabled: bool = True
    groq_api_key: SecretStr | None = None
    groq_model: str | None = None
    groq_timeout_seconds: int = 60

    # Groq usage limits per production job
    groq_max_calls_per_job: int = 2
    groq_max_tokens_per_job: int = 12000

    # Research configuration
    research_max_search_results: int = 8
    research_max_sources: int = 5
    research_max_chars_per_source: int = 12000

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()