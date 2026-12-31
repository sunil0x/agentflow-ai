import threading

from fastapi.testclient import TestClient

from app import main
from app.services import auto_sync


def test_sync_repeats_and_survives_failures(monkeypatch):
    stop = threading.Event()
    calls = []

    def catch_up():
        calls.append(1)
        if len(calls) == 1:
            raise RuntimeError("boom")
        stop.set()

    monkeypatch.setattr(auto_sync, "catch_up", catch_up)

    auto_sync.run_periodically(stop, 0)

    assert len(calls) == 2


def test_server_syncs_by_itself_only_when_an_interval_is_set(monkeypatch):
    synced = threading.Event()
    monkeypatch.setattr(auto_sync, "catch_up", synced.set)

    with TestClient(main.app):
        assert not synced.wait(0.2)

    monkeypatch.setattr(main, "SYNC_INTERVAL_MINUTES", 5)
    with TestClient(main.app):
        assert synced.wait(2)
