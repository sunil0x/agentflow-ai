import base64
from datetime import datetime, timezone
from unittest.mock import MagicMock

import pytest
from cryptography.fernet import Fernet
from fastapi.testclient import TestClient
from google.auth.exceptions import RefreshError

from app import config
from app.main import app
from app.prompts import build_email_prompt
from app.schema.classification import ClassifyRequest
from app.schema.email import EmailInput
from app.security import access
from app.services import gmail_reader
from app.services.email_parser import parse_message


def part(mime_type, text, charset="utf-8", **extra):
    data = base64.urlsafe_b64encode(text.encode(charset)).decode().rstrip("=")
    return {
        "mimeType": mime_type,
        "headers": [{"name": "Content-Type", "value": f"{mime_type}; charset={charset}"}],
        "body": {"data": data},
        **extra,
    }


def message(*parts, headers=(), snippet=""):
    return {
        "id": "m1",
        "snippet": snippet,
        "payload": {
            "mimeType": "multipart/mixed",
            "headers": [{"name": name, "value": value} for name, value in headers],
            "parts": list(parts),
        },
    }


def test_plain_text_is_preferred_and_attachments_are_ignored():
    parsed = parse_message(
        message(
            {
                "mimeType": "multipart/alternative",
                "parts": [
                    part("text/plain", "Café at 5?\r\n\r\n  See you.", "iso-8859-1"),
                    part("text/html", "<p>html version</p>"),
                ],
            },
            part("text/plain", "attached file", filename="notes.txt"),
            headers=[("From", "=?utf-8?b?UsOhbQ==?= <ram@example.com>"), ("Subject", "नमस्ते")],
        )
    )

    assert parsed["body"] == "Café at 5?\nSee you."
    assert parsed["sender"] == "Rám <ram@example.com>"
    assert parsed["subject"] == "नमस्ते"


def test_html_only_mail_becomes_readable_text():
    markup = (
        "<html><head><style>p {color: red}</style></head><body>"
        "<p>Big&nbsp;sale\u034f</p><script>track()</script><div>50% off</div></body></html>"
    )

    assert parse_message(message(part("text/html", markup)))["body"] == "Big sale\n50% off"


@pytest.mark.parametrize(
    "raw, body",
    [
        (message(snippet="It&#39;s here"), "It's here"),
        (message(), "(no text content)"),
        (message(part("text/plain", "a\x00" * 30_000)), "a" * 20_000),
    ],
)
def test_every_message_can_be_classified(raw, body):
    parsed = parse_message(raw)

    assert parsed["body"] == body
    ClassifyRequest.model_validate({k: v for k, v in parsed.items() if k != "id"})


def test_received_time_comes_from_gmail_not_the_date_header():
    raw = message(headers=[("Date", "Mon, 1 Jan 2001 00:00:00 +0000")])
    raw["internalDate"] = "1798740000000"

    assert parse_message(raw)["received_at"].timestamp() == 1798740000


def test_attachments_are_described_but_inline_pictures_are_not():
    def file(name, mime_type, disposition):
        return {
            "mimeType": mime_type,
            "filename": name,
            "headers": [{"name": "Content-Disposition", "value": disposition}],
            "body": {"attachmentId": "x", "size": 120},
        }

    parsed = parse_message(
        message(
            part("text/plain", "see attached"),
            file("invoice.pdf", "application/pdf", "attachment; filename=invoice.pdf"),
            file("logo.png", "image/png", "inline; filename=logo.png"),
        )
    )

    assert parsed["attachments"] == [
        {"name": "invoice.pdf", "type": "application/pdf", "size": 120}
    ]
    assert parsed["body"] == "see attached"
    request = ClassifyRequest.model_validate({k: v for k, v in parsed.items() if k != "id"})
    prompt = build_email_prompt(EmailInput(**request.model_dump()))
    assert "invoice.pdf (application/pdf)" in prompt


@pytest.fixture
def gmail(monkeypatch):
    token = Fernet(config.TOKEN_ENCRYPTION_KEY).encrypt(b"refresh-1")
    monkeypatch.setattr(gmail_reader, "get_account", lambda: {"refresh_token": token})
    session = MagicMock()
    session.__enter__.return_value = session
    monkeypatch.setattr(gmail_reader, "AuthorizedSession", lambda credentials: session)
    return session


def reply(payload, status=200):
    return MagicMock(status_code=status, json=MagicMock(return_value=payload))


def test_messages_are_listed_and_deleted_ones_skipped(gmail):
    gmail.get.side_effect = [
        reply({"messages": [{"id": "gone"}, {"id": "m1"}]}),
        reply({}, status=404),
        reply(message(part("text/plain", "hello"), headers=[("From", "a@example.com")])),
    ]

    response = TestClient(app).get("/gmail/messages", params={"limit": 2})

    [email] = response.json()
    assert (email["id"], email["sender"], email["body"]) == ("m1", "a@example.com", "hello")
    assert gmail.get.call_args_list[0].kwargs["params"] == {"maxResults": 2, "labelIds": "INBOX"}


def test_skipped_messages_are_not_downloaded(gmail):
    gmail.get.side_effect = [reply({"messages": [{"id": "seen"}]})]

    assert gmail_reader.list_messages(5, skip=set) == []
    assert gmail.get.call_count == 1


def test_since_lists_every_page(gmail):
    gmail.get.side_effect = [
        reply({"messages": [{"id": "b"}], "nextPageToken": "page-2"}),
        reply({"messages": [{"id": "a"}]}),
    ]
    listed = []

    def skip(ids):
        listed.extend(ids)
        return set(ids)

    since = datetime.fromtimestamp(1798740000, timezone.utc)
    gmail_reader.list_messages(1, skip, since)

    assert listed == ["b", "a"]
    first, second = (call.kwargs["params"] for call in gmail.get.call_args_list)
    assert first["q"] == second["q"] == "after:1798740000"
    assert second["pageToken"] == "page-2"


def test_revoked_token_asks_to_connect_again(gmail):
    gmail.get.side_effect = RefreshError("invalid_grant")

    response = TestClient(app).get("/gmail/messages")

    assert response.status_code == 409
    assert "connect Gmail again" in response.json()["detail"]


def test_messages_need_a_connected_account_and_the_api_key(monkeypatch):
    client = TestClient(app)
    monkeypatch.setattr(gmail_reader, "get_account", lambda: None)
    assert client.get("/gmail/messages").status_code == 409

    monkeypatch.setattr(access, "APP_API_KEY", "k" * 32)
    assert client.get("/gmail/messages").status_code == 401
