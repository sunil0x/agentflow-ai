import threading

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import auto_sync


@pytest.fixture
def synced(monkeypatch):
    event = threading.Event()
    monkeypatch.setattr(auto_sync, "catch_up", event.set)
    return event


def test_sync_repeats_and_survives_failures(monkeypatch, saved_settings):
    saved_settings["sync_interval_minutes"] = 1
    sync = auto_sync.AutoSync()
    calls = []

    def catch_up():
        calls.append(1)
        if len(calls) == 1:
            sync.wake()  # skip the one-minute wait
            raise RuntimeError("boom")
        sync.stop()

    monkeypatch.setattr(auto_sync, "catch_up", catch_up)

    sync.run()

    assert len(calls) == 2


def test_turning_sync_on_in_the_settings_starts_it_without_a_restart(synced):
    with TestClient(app) as client:
        assert not synced.wait(0.2)

        response = client.patch("/settings", json={"sync_interval_minutes": 5})

        assert response.json()["sync_interval_minutes"] == 5
        assert synced.wait(2)


def test_sync_waits_and_retries_when_settings_cannot_be_read(monkeypatch, synced):
    def fail():
        raise RuntimeError("database down")

    monkeypatch.setattr(auto_sync, "get_settings", fail)

    assert auto_sync.AutoSync().run_once() == auto_sync.RETRY_SECONDS
    assert not synced.is_set()
