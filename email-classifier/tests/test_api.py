import psycopg
import pytest

from unittest.mock import MagicMock
from app.providers import groq
from app.providers.groq import GroqProvider

from app.api import classify as classify_api
from app.api import health as health_api
from app.providers.base import ProviderResponseError, ProviderUnavailableError


def test_classify_saves_result_and_returns_it_in_history(client, email):
    response = client.post("/classify", json=email)

    assert response.status_code == 200
    saved = response.json()
    assert saved["review_status"] == "accepted"
    assert saved["provider"] == "ollama"
    assert client.get("/history").json()[0]["id"] == saved["id"]
    assert client.get(f"/history/{saved['id']}").json()["body"] == email["body"]


def test_low_confidence_needs_review(client, llm, email):
    llm.return_value.confidence = 0.79

    assert client.post("/classify", json=email).json()["review_status"] == "need_review"


@pytest.mark.parametrize(
    "change",
    [
        {"body": "   "},
        {"body": "x" * 20_001},
        {"body": "null\x00character"},
        {"sender": ""},
        {"subject": None},
    ],
    ids=["blank body", "body too long", "null character", "empty sender", "null subject"],
)
def test_invalid_input_is_rejected_before_calling_the_llm(client, llm, email, change):
    response = client.post("/classify", json={**email, **change})

    assert response.status_code == 422
    llm.assert_not_called()


@pytest.mark.parametrize(
    "path, status",
    [
        ("/history/999", 404),
        (f"/history/{2**63}", 422),
        (f"/history?offset={2**63}", 422),
        ("/history?limit=101", 422),
    ],
)
def test_history_rejects_bad_requests(client, path, status):
    assert client.get(path).status_code == status


@pytest.mark.parametrize(
    "error, status",
    [(ProviderUnavailableError("down"), 503), (ProviderResponseError("bad"), 502)],
)
def test_provider_failure_saves_nothing_and_logs_no_email_content(
    client, llm, database, email, caplog, error, status
):
    llm.side_effect = error

    assert client.post("/classify", json=email).status_code == status
    assert database == []
    assert "failed after" in caplog.text
    assert email["body"] not in caplog.text


@pytest.mark.parametrize(
    "error, status",
    [(psycopg.OperationalError("refused"), 503), (psycopg.DataError("secret row"), 500)],
)
def test_database_errors(client, monkeypatch, caplog, error, status):
    def fail(limit, offset):
        raise error

    monkeypatch.setattr(classify_api, "list_history", fail)

    assert client.get("/history").status_code == status
    assert "secret row" not in caplog.text


def test_health_reports_database_down(client, monkeypatch):
    def fail():
        raise psycopg.OperationalError("refused")

    monkeypatch.setattr(health_api, "get_connection", fail)

    assert client.get("/health").status_code == 503


@pytest.mark.parametrize("name", ["ollama", "groq"])
def test_provider_can_be_chosen_per_request(client, llm, email, monkeypatch, name):
    monkeypatch.setattr(GroqProvider, "_send", MagicMock(return_value=llm.return_value))

    saved = client.post(f"/classify?provider={name}", json=email).json()

    assert saved["provider"] == name


def test_unknown_provider_is_rejected(client, llm, email):
    assert client.post("/classify?provider=abc", json=email).status_code == 422
    llm.assert_not_called()


def test_unconfigured_provider_saves_nothing(client, database, email, monkeypatch):
    monkeypatch.setattr(groq, "GROQ_API_KEY", None)

    assert client.post("/classify?provider=groq", json=email).status_code == 503
    assert database == []