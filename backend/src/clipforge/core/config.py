
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Project root: 
PROJECT_ROOT = Path(__file__).resolve().parents[4]

# Persistent application data directory
DATA_DIR = PROJECT_ROOT / "data"

class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    app_name: str = "ClipForge AI"
    app_version: str = "0.1.0"
    environment: str = "development"
    debug: bool = True
    log_level: str = "INFO"
    

    database_url: str = (
        f"sqlite+aiosqlite:///{(DATA_DIR / 'clipforge.db').as_posix()}"
    )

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
