from unittest.mock import MagicMock

import pytest
import requests
from cryptography.fernet import Fernet

from app import config
from app.services import gmail_auth, provider_status


def test_settings_start_from_env_and_only_sent_fields_change(client, saved_settings):
    assert client.get("/settings").json() == {
        "default_provider": "ollama",
        "sync_interval_minutes": None,
        "review_threshold": 0.8,
    }

    client.patch("/settings", json={"sync_interval_minutes": 10})
    client.patch("/settings", json={"sync_interval_minutes": None})

    assert saved_settings == {"sync_interval_minutes": None}


@pytest.mark.parametrize(
    "change",
    [{}, {"review_threshold": 1.1}, {"sync_interval_minutes": 0}, {"default_provider": "abc"}],
)
def test_invalid_settings_are_rejected(client, saved_settings, change):
    assert client.patch("/settings", json=change).status_code == 422
    assert saved_settings == {}


def test_new_emails_follow_the_saved_settings(client, email, saved_settings, monkeypatch, llm):
    from app.providers.groq import GroqProvider

    monkeypatch.setattr(GroqProvider, "_send", MagicMock(return_value=llm.return_value))
    client.patch("/settings", json={"default_provider": "groq", "review_threshold": 0.95})

    saved = client.post("/classify", json=email).json()

    assert (saved["provider"], saved["review_status"]) == ("groq", "need_review")


def test_a_provider_without_a_key_cannot_be_the_default(client, saved_settings, monkeypatch):
    monkeypatch.setattr(config, "GEMINI_API_KEY", None)

    assert client.patch("/settings", json={"default_provider": "gemini"}).status_code == 409
    assert saved_settings == {}


def test_provider_status_tells_problems_apart(client, monkeypatch):
    def get(url, **kwargs):
        if "11434" in url:
            raise requests.ConnectionError
        return MagicMock(status_code=401 if "groq" in url else 200)

    monkeypatch.setattr(provider_status.requests, "get", get)

    result = {p["name"]: p["detail"] or p["status"] for p in client.get("/providers/status").json()}

    assert result == {
        "ollama": "Ollama is not running",
        "gemini": "ready",
        "groq": "The API key was rejected",
    }


@pytest.mark.parametrize(
    "reply, revoked",
    [(MagicMock(status_code=200), True), (requests.ConnectionError(), False)],
)
def test_disconnect_always_deletes_the_token(client, monkeypatch, reply, revoked):
    token = Fernet(config.TOKEN_ENCRYPTION_KEY).encrypt(b"refresh-1")
    delete, post = MagicMock(), MagicMock(side_effect=[reply])
    monkeypatch.setattr(gmail_auth, "get_account", lambda: {"refresh_token": token})
    monkeypatch.setattr(gmail_auth, "delete_account", delete)
    monkeypatch.setattr(gmail_auth.requests, "post", post)

    assert client.delete("/auth/google").json() == {"revoked": revoked}
    assert post.call_args.kwargs["data"] == {"token": "refresh-1"}
    delete.assert_called_once()
