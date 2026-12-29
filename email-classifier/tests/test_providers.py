from unittest.mock import MagicMock

import openai
import pytest
import requests

from app import config
from app.providers.base import ProviderResponseError, ProviderUnavailableError
from app.providers.factory import get_provider
from app.providers.gemini import GeminiProvider, gemini_errors
from app.providers.groq import GroqProvider
from app.schema.email import EmailInput


@pytest.fixture
def message(email):
    return EmailInput(**email)


@pytest.mark.parametrize(
    "failure, expected",
    [
        (requests.ConnectionError(), ProviderUnavailableError),
        (requests.Timeout(), ProviderUnavailableError),
        (requests.HTTPError(), ProviderResponseError),
    ],
)
def test_ollama_request_errors(monkeypatch, message, failure, expected):
    monkeypatch.setattr(requests, "post", MagicMock(side_effect=failure))

    with pytest.raises(expected):
        get_provider("ollama").classify(message)


@pytest.mark.parametrize(
    "content",
    [
        "not json",
        '{"category":"work","priority":"low","confidence":95,"summary":"","suggested_reply":""}',
    ],
    ids=["not json", "confidence out of range"],
)
def test_unusable_model_output(monkeypatch, message, content):
    response = MagicMock()
    response.json.return_value = {"message": {"content": content}}
    monkeypatch.setattr(requests, "post", MagicMock(return_value=response))

    with pytest.raises(ProviderResponseError):
        get_provider("ollama").classify(message)


@pytest.mark.parametrize(
    "status, expected",
    [(429, ProviderUnavailableError), (500, ProviderUnavailableError), (401, ProviderResponseError)],
)
def test_cloud_provider_status_errors(monkeypatch, message, status, expected):
    groq = GroqProvider()
    gemini = GeminiProvider()
    response = MagicMock(status_code=status)
    monkeypatch.setattr(
        groq.client.chat.completions,
        "create",
        MagicMock(side_effect=openai.APIStatusError("x", response=response, body=None)),
    )
    monkeypatch.setattr(
        gemini.client.interactions,
        "create",
        MagicMock(side_effect=gemini_errors.APIStatusError("x", response=response, body=None)),
    )

    for provider in (groq, gemini):
        with pytest.raises(expected):
            provider.classify(message)


@pytest.mark.parametrize("value", ["abc", "0", "601", "nan"])
def test_invalid_number_setting_is_rejected(monkeypatch, value):
    monkeypatch.setenv("LLM_TIMEOUT", value)

    with pytest.raises(ValueError, match="LLM_TIMEOUT"):
        config.get_number("LLM_TIMEOUT", None, 1, 600)


def test_unknown_provider_is_rejected():
    with pytest.raises(ValueError, match="Valid values"):
        get_provider("abc")
