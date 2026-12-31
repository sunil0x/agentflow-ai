"""Settings the dashboard can change. The values in .env are the starting point."""

from app import config
from app.database.settings import load_settings, save_settings
from app.schema.dashboard import AppSettings


def is_configured(provider: str) -> bool:
    keys = {"gemini": config.GEMINI_API_KEY, "groq": config.GROQ_API_KEY}
    return provider == "ollama" or bool(keys[provider])


def get_settings() -> AppSettings:
    defaults = {
        "default_provider": config.LLM_PROVIDER,
        "sync_interval_minutes": config.SYNC_INTERVAL_MINUTES,
        "review_threshold": config.REVIEW_THRESHOLD,
    }
    return AppSettings(**{**defaults, **load_settings()})


def update_settings(changes: dict) -> AppSettings:
    provider = changes.get("default_provider")
    if provider and not is_configured(provider):
        raise ValueError(f"{provider} has no API key in .env")
    save_settings(changes)
    return get_settings()
