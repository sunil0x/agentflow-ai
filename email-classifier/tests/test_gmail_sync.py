import pytest

from app.providers.base import ProviderResponseError, ProviderUnavailableError
from app.services import gmail_sync


@pytest.fixture
def inbox(monkeypatch, database):
    """Newest first, like Gmail."""
    emails = [
        {
            "id": message_id,
            "sender": "a@example.com",
            "recipient": "me@example.com",
            "subject": message_id,
            "date": "",
            "body": "hello",
        }
        for message_id in ("new", "old")
    ]
    monkeypatch.setattr(
        gmail_sync,
        "classified_gmail_ids",
        lambda ids: {row["gmail_message_id"] for row in database} & set(ids),
    )

    def list_messages(limit, skip, since=None):
        known = skip([email["id"] for email in emails])
        return [dict(email) for email in emails if email["id"] not in known]

    monkeypatch.setattr(gmail_sync, "list_messages", list_messages)


@pytest.fixture(autouse=True)
def sync_log(monkeypatch):
    log = {"results": [], "failures": []}
    monkeypatch.setattr(gmail_sync, "save_sync_result", log["results"].append)
    monkeypatch.setattr(
        gmail_sync, "record_failure", lambda *failure: log["failures"].append(failure)
    )
    return log


def sync(client):
    return client.post("/gmail/sync")


def subjects(response):
    return [email["subject"] for email in response.json()["classified"]]


def test_each_email_is_classified_only_once(client, inbox, database, llm):
    assert subjects(sync(client)) == ["new", "old"]

    second = sync(client).json()

    assert (second["classified"], second["already_classified"]) == ([], 2)
    assert [row["gmail_message_id"] for row in database] == ["old", "new"]
    assert llm.call_count == 2


def test_a_bad_answer_is_counted_and_retried_next_time(client, inbox, llm, sync_log):
    good = llm.return_value
    llm.side_effect = [ProviderResponseError("bad"), good]

    first = sync(client)

    assert (first.json()["failed"], subjects(first)) == (1, ["new"])
    assert sync_log == {"results": [None], "failures": [("old", "ollama", "bad")]}
    llm.side_effect = None
    assert subjects(sync(client)) == ["old"]


def test_an_unavailable_llm_stops_the_sync_and_keeps_what_was_done(
    client, inbox, database, llm, sync_log
):
    llm.side_effect = [llm.return_value, ProviderUnavailableError("ollama is unavailable")]

    response = sync(client)

    assert subjects(response) == ["old"]
    assert response.json()["stopped"] == "ollama is unavailable"
    assert sync_log["results"] == ["ollama is unavailable"]
    assert len(database) == 1


def test_an_llm_that_is_down_from_the_start_is_an_error(client, inbox, database, llm, sync_log):
    llm.side_effect = ProviderUnavailableError("ollama is unavailable")

    assert sync(client).status_code == 503
    assert sync_log["results"] == ["ollama is unavailable"]
    assert database == []


def test_catch_up_continues_from_the_last_complete_run(monkeypatch):
    account = {"email": "me@example.com", "synced_at": None}
    result = {"stopped": "ollama is unavailable"}
    since_values = []

    def sync_inbox(limit, since):
        since_values.append(since)
        return result

    monkeypatch.setattr(gmail_sync, "sync_inbox", sync_inbox)
    monkeypatch.setattr(gmail_sync, "get_account", lambda: account)
    monkeypatch.setattr(
        gmail_sync, "save_synced_at", lambda email, time: account.update(synced_at=time)
    )

    gmail_sync.catch_up()
    assert account["synced_at"] is None  # stopped early, so nothing is marked done

    result["stopped"] = None
    gmail_sync.catch_up()
    first_complete = account["synced_at"]
    gmail_sync.catch_up()

    assert since_values == [None, None, first_complete - gmail_sync.OVERLAP]


def test_a_second_sync_is_refused_while_one_runs(client, inbox):
    with gmail_sync._lock:
        assert sync(client).status_code == 409

    assert sync(client).status_code == 200
