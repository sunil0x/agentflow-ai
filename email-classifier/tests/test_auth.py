import pytest

from app.security import access

KEY = "k" * 32


@pytest.fixture
def protected(monkeypatch):
    monkeypatch.setattr(access, "APP_API_KEY", KEY)


@pytest.mark.parametrize(
    "headers",
    [{}, {"X-API-Key": "wrong"}, {"X-API-Key": b"\xe9"}],
    ids=["missing", "wrong", "not ascii"],
)
def test_data_endpoints_reject_bad_keys(client, llm, email, protected, headers):
    assert client.post("/classify", json=email, headers=headers).status_code == 401
    assert client.get("/history", headers=headers).status_code == 401
    assert client.get("/history/1", headers=headers).status_code == 401
    llm.assert_not_called()


def test_correct_key_works_and_status_route_stays_open(client, email, protected):
    headers = {"X-API-Key": KEY}

    assert client.post("/classify", json=email, headers=headers).status_code == 200
    assert client.get("/").status_code == 200