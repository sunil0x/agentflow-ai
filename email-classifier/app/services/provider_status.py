"""Check that each provider answers, without sending it any email."""

from concurrent.futures import ThreadPoolExecutor

import requests

from app import config
from app.services.app_settings import is_configured

TIMEOUT = 5  # seconds
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models"
GROQ_URL = "https://api.groq.com/openai/v1/models"


def _ollama():
    url = config.OLLAMA_URL.rsplit("/api/", 1)[0] + "/api/tags"
    response = requests.get(url, timeout=TIMEOUT)
    response.raise_for_status()
    installed = {model["name"] for model in response.json().get("models", [])}
    model = config.OLLAMA_MODEL
    if model in installed or f"{model}:latest" in installed:
        return "ready", None
    return "error", f"Model not installed. Run: ollama pull {model}"


def _cloud(url, model, headers):
    response = requests.get(f"{url}/{model}", headers=headers, timeout=TIMEOUT)
    # Gemini answers 400 to a wrong key.
    if response.status_code in (400, 401, 403):
        return "error", "The API key was rejected"
    if response.status_code == 404:
        return "error", f"Model {model} was not found"
    response.raise_for_status()
    return "ready", None


def _gemini():
    return _cloud(GEMINI_URL, config.GEMINI_MODEL, {"x-goog-api-key": config.GEMINI_API_KEY})


def _groq():
    headers = {"Authorization": f"Bearer {config.GROQ_API_KEY}"}
    return _cloud(GROQ_URL, config.GROQ_MODEL, headers)


CHECKS = {"ollama": _ollama, "gemini": _gemini, "groq": _groq}


def _check(name: str) -> dict:
    if not is_configured(name):
        return {"name": name, "status": "not_configured", "detail": "No API key in .env"}
    try:
        status, detail = CHECKS[name]()
    except (requests.RequestException, ValueError, KeyError):
        status = "error"
        detail = "Ollama is not running" if name == "ollama" else "Could not be reached"
    return {"name": name, "status": status, "detail": detail}


def check_providers() -> list[dict]:
    with ThreadPoolExecutor(len(CHECKS)) as pool:
        return list(pool.map(_check, CHECKS))
