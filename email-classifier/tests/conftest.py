import os

# Set before the app is imported. These override .env, so tests behave the same on
# every machine and can't reach the real database or a paid API.
os.environ.update(
    LLM_PROVIDER="ollama",
    LLM_TIMEOUT="",
    OLLAMA_URL="",
    OLLAMA_MODEL="",
    REVIEW_THRESHOLD="0.8",
    LOG_LEVEL="INFO",
    GEMINI_API_KEY="test-key",
    GROQ_API_KEY="test-key",
    DB_PORT="1",
    APP_API_KEY="",
    GOOGLE_CLIENT_ID="test-id",
    GOOGLE_CLIENT_SECRET="test-secret",
    GOOGLE_REDIRECT_URI="http://localhost:8000/auth/google/callback",
    TOKEN_ENCRYPTION_KEY="A" * 43 + "=",
    SYNC_INTERVAL_MINUTES="",
)

from datetime import datetime, timezone
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from app.api import classify as classify_api
from app.main import app
from app.schema.email import EmailAnalysis
from app.services import app_settings, classification_services


@pytest.fixture(autouse=True)
def saved_settings(monkeypatch):
    saved = {}
    monkeypatch.setattr(app_settings, "load_settings", lambda: saved)
    monkeypatch.setattr(app_settings, "save_settings", saved.update)
    return saved


@pytest.fixture
def database(monkeypatch):
    rows = []

    def save(**fields):
        row = {"id": len(rows) + 1, "created_at": datetime.now(timezone.utc), **fields}
        rows.append(row)
        return row

    monkeypatch.setattr(classification_services, "save_classification", save)
    monkeypatch.setattr(
        classify_api, "list_history", lambda limit, offset: rows[::-1][offset:offset + limit]
    )
    monkeypatch.setattr(
        classify_api, "get_by_id", lambda i: next((r for r in rows if r["id"] == i), None)
    )
    return rows


@pytest.fixture
def llm(monkeypatch):
    fake = MagicMock(
        return_value=EmailAnalysis(
            category="work", priority="high", confidence=0.9, summary="s", suggested_reply="r"
        )
    )
    monkeypatch.setattr(classification_services.provider, "_send", fake)
    return fake


@pytest.fixture
def client(database, llm):
    return TestClient(app)


@pytest.fixture
def email():
    return {
        "sender": "hr@example.com",
        "recipient": "student@example.com",
        "subject": "Interview",
        "date": "2026-12-29",
        "body": "You have been shortlisted.",
    }
