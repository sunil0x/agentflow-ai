from types import SimpleNamespace
from unittest.mock import MagicMock
from urllib.parse import parse_qs, urlparse

import pytest
from cryptography.fernet import Fernet
from fastapi.testclient import TestClient
from google_auth_oauthlib.flow import Flow
from oauthlib.oauth2 import OAuth2Error

from app import config
from app.main import app
from app.security import access
from app.services import gmail_auth


@pytest.fixture
def saved(monkeypatch):
    accounts = []
    monkeypatch.setattr(gmail_auth, "save_account", lambda *row: accounts.append(row))
    return accounts


@pytest.fixture
def google(monkeypatch):
    session = MagicMock()
    session.get.return_value.json.return_value = {"emailAddress": "me@example.com"}
    fetch_token = MagicMock()
    monkeypatch.setattr(Flow, "fetch_token", fetch_token)
    monkeypatch.setattr(Flow, "authorized_session", lambda self: session)
    monkeypatch.setattr(
        Flow, "credentials", property(lambda self: SimpleNamespace(refresh_token="refresh-1"))
    )
    return fetch_token


def start(client):
    url = client.get("/auth/google/login").json()["auth_url"]
    return {key: values[0] for key, values in parse_qs(urlparse(url).query).items()}


def test_login_saves_the_refresh_token_encrypted_and_only_once(saved, google):
    client = TestClient(app)
    query = start(client)
    assert query["scope"] == "https://www.googleapis.com/auth/gmail.readonly"
    assert query["access_type"] == "offline"

    params = {"state": query["state"], "code": "abc"}
    response = client.get("/auth/google/callback", params=params)

    assert response.json() == {"connected": True, "email": "me@example.com"}
    [(email, token)] = saved
    assert b"refresh-1" not in token
    assert Fernet(config.TOKEN_ENCRYPTION_KEY).decrypt(token) == b"refresh-1"
    assert client.get("/auth/google/callback", params=params).status_code == 400
    assert len(saved) == 1


@pytest.mark.parametrize("params", [{"state": "forged", "code": "abc"}, {"state": "x"}])
def test_callback_rejects_forged_or_cancelled_logins(saved, google, params):
    response = TestClient(app).get("/auth/google/callback", params=params)

    assert response.status_code == 400
    google.assert_not_called()
    assert saved == []


def test_sign_in_from_the_dashboard_returns_there(saved, google):
    client = TestClient(app, follow_redirects=False)

    def finish(**extra):
        url = client.get("/auth/google/login?from_dashboard=true").json()["auth_url"]
        state = parse_qs(urlparse(url).query)["state"][0]
        response = client.get("/auth/google/callback", params={"state": state, **extra})
        return response.headers["location"]

    assert finish(code="abc") == "/app/settings/gmail?gmail=connected"
    assert finish() == "/app/settings/gmail?gmail=cancelled"
    google.side_effect = OAuth2Error()
    assert finish(code="abc") == "/app/settings/gmail?gmail=failed"
    assert len(saved) == 1


def test_google_failure_saves_nothing(saved, google):
    google.side_effect = OAuth2Error()
    client = TestClient(app)
    params = {"state": start(client)["state"], "code": "abc"}

    assert client.get("/auth/google/callback", params=params).status_code == 502
    assert saved == []


def test_login_needs_the_api_key_but_callback_does_not(monkeypatch):
    monkeypatch.setattr(access, "APP_API_KEY", "k" * 32)
    client = TestClient(app)

    assert client.get("/auth/google/login").status_code == 401
    assert client.get("/auth/google/callback", params={"state": "x"}).status_code == 400


def test_login_reports_a_missing_encryption_key(monkeypatch):
    monkeypatch.setattr(config, "TOKEN_ENCRYPTION_KEY", "")

    assert TestClient(app).get("/auth/google/login").status_code == 503
