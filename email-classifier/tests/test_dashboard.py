import pytest
from fastapi.testclient import TestClient

from app.api import emails as emails_api
from app.database import emails
from app.main import app
from app.security import access
from app.services import classification_services

KEY = "k" * 32
DASHBOARD = {"X-Dashboard": "1"}


@pytest.fixture
def browser(monkeypatch):
    monkeypatch.setattr(access, "APP_API_KEY", KEY)
    monkeypatch.setattr(emails_api.emails, "count_emails", lambda: dict.fromkeys(
        ("total", "work", "personal", "promotional", "spam", "need_review"), 0
    ))
    return TestClient(app)


def test_sign_in_gives_a_session_that_never_contains_the_key(browser):
    assert browser.get("/emails/counts").status_code == 401
    assert browser.post("/session", json={"key": "wrong"}).status_code == 401
    assert browser.get("/session").json() == {"required": True, "signed_in": False}

    response = browser.post("/session", json={"key": KEY})

    cookie = response.headers["set-cookie"]
    assert "HttpOnly" in cookie and "SameSite=strict" in cookie and KEY not in cookie
    assert browser.get("/emails/counts").status_code == 200

    browser.delete("/session")
    assert browser.get("/emails/counts").status_code == 401


@pytest.mark.parametrize("change", ["expired", "forged", "junk"])
def test_bad_session_cookies_are_rejected(browser, monkeypatch, change):
    if change == "expired":
        monkeypatch.setattr(access, "SESSION_SECONDS", -1)
        cookie = access.create_session()
    elif change == "forged":
        cookie = "9999999999." + access.create_session().split(".")[1]
    else:
        cookie = "junk"
    browser.cookies.set(access.SESSION_COOKIE, cookie)

    assert browser.get("/emails/counts").status_code == 401


def test_other_sites_cannot_use_the_session_to_change_data(browser, monkeypatch):
    monkeypatch.setattr(emails, "set_review_status", lambda *args: None)
    browser.post("/session", json={"key": KEY})
    change = {"review_status": "need_review"}

    assert browser.patch("/emails/1", json=change).status_code == 403
    assert browser.patch("/emails/1", json=change, headers=DASHBOARD).status_code == 404


@pytest.mark.parametrize(
    "change", [{}, {"category": "news"}, {"category": "work", "review_status": "accepted"}]
)
def test_invalid_changes_are_rejected(client, change):
    assert client.patch("/emails/1", json=change).status_code == 422


def test_reclassify_uses_the_saved_email(client, llm, email, monkeypatch):
    stored = {**email, "attachments": [], "id": 7, "category": "spam"}
    saved = {}
    monkeypatch.setattr(classification_services, "get_email", lambda i: stored if i == 7 else None)
    monkeypatch.setattr(
        classification_services, "replace_prediction", lambda i, **fields: saved.update(fields)
    )

    classification_services.reclassify(7)

    assert llm.call_args.args[0].body == email["body"]
    assert (saved["category"], saved["provider"]) == ("work", "ollama")
    assert saved["latency_ms"] >= 0
    assert client.post("/emails/8/reclassify").status_code == 404
