"""
config.py — Application configuration and environment variable loading.
Uses pydantic-settings to validate and load all environment variables from .env file.
All settings are accessed via the singleton `settings` object imported from this module.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # ── Application ────────────────────────────────────────────────────────────
    app_name: str = "AI Lead Nurturing Agent"
    app_version: str = "1.0.0"
    debug: bool = False

    # ── Database ───────────────────────────────────────────────────────────────
    database_url: str = "sqlite:///./digitaludaan.db"

    # ── Google Gemini AI ───────────────────────────────────────────────────────
    gemini_api_key: str = "your_key_here"
    gemini_model: str = "gemini-1.5-flash"

    # ── CORS ───────────────────────────────────────────────────────────────────
    frontend_url: str = "http://localhost:5173"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    """Return cached Settings instance — safe for dependency injection."""
    return Settings()


# Module-level singleton for direct imports
settings = get_settings()
