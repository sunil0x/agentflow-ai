"""Turn a Gmail API message into the fields the classifier takes."""

import base64
import html
import re
from datetime import datetime
from email.header import decode_header, make_header
from email.message import Message
from html.parser import HTMLParser

# Invisible characters that marketing emails use as padding.
PADDING = re.compile("[\x00\u00ad\u034f\u200b\u2060\ufeff]")


class _TextExtractor(HTMLParser):
    HIDDEN = {"script", "style", "title"}
    BLOCKS = {"br", "p", "div", "tr", "li", "table", "h1", "h2", "h3", "h4"}

    def __init__(self):
        super().__init__()
        self.pieces = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.HIDDEN:
            self.hidden += 1
        elif tag in self.BLOCKS:
            self.pieces.append("\n")

    def handle_endtag(self, tag):
        if tag in self.HIDDEN:
            self.hidden = max(self.hidden - 1, 0)
        elif tag in self.BLOCKS:
            self.pieces.append("\n")

    def handle_data(self, data):
        if not self.hidden:
            self.pieces.append(data)


def html_to_text(markup: str) -> str:
    extractor = _TextExtractor()
    extractor.feed(markup)
    extractor.close()
    return "".join(extractor.pieces)


def _clean(text: str) -> str:
    lines = (" ".join(line.split()) for line in PADDING.sub("", text).splitlines())
    return "\n".join(line for line in lines if line)


def _headers(part: dict) -> dict[str, str]:
    return {h["name"].lower(): h["value"] for h in part.get("headers", [])}


def _decode_header(value: str) -> str:
    try:
        return str(make_header(decode_header(value)))
    except (LookupError, ValueError):
        return value


def _walk(part: dict):
    yield part
    for child in part.get("parts", []):
        yield from _walk(child)


def _decode_part(part: dict) -> str:
    data = part.get("body", {}).get("data", "")
    raw = base64.urlsafe_b64decode(data + "=" * (-len(data) % 4))
    content_type = Message()
    content_type["Content-Type"] = _headers(part).get("content-type", "")
    try:
        return raw.decode(content_type.get_content_charset() or "utf-8", errors="replace")
    except LookupError:  # unknown charset name
        return raw.decode("utf-8", errors="replace")


def _body(payload: dict, mime_type: str) -> str:
    return "\n".join(
        _decode_part(part)
        for part in _walk(payload)
        if part.get("mimeType") == mime_type and not part.get("filename")
    )


def _attachments(payload: dict) -> list[dict]:
    """Name, type and size of each attached file. Nothing is downloaded."""
    found = []
    for part in _walk(payload):
        name = _clean(part.get("filename", "")).replace("\n", " ")
        if not name:
            continue
        mime_type = part.get("mimeType", "")
        disposition = _headers(part).get("content-disposition", "").lower()
        # Signature logos and pictures inside the text are not really attachments.
        if mime_type.startswith("image/") and disposition.startswith("inline"):
            continue
        found.append(
            {
                "name": name[:255],
                "type": mime_type[:255],
                "size": part.get("body", {}).get("size", 0),
            }
        )
    return found[:20]


def received_time(message: dict) -> datetime | None:
    """When Gmail received the message, in this computer's time zone."""
    milliseconds = message.get("internalDate")
    if milliseconds is None:
        return None
    return datetime.fromtimestamp(int(milliseconds) / 1000).astimezone()


def parse_message(message: dict) -> dict:
    """Return the id and the classifier's input fields, within its limits."""
    payload = message.get("payload", {})
    headers = _headers(payload)

    def header(name: str, limit: int, default: str = "") -> str:
        value = _clean(_decode_header(headers.get(name, "")))
        return value[:limit] or default

    body = (
        _clean(_body(payload, "text/plain"))
        or _clean(html_to_text(_body(payload, "text/html")))
        or _clean(html.unescape(message.get("snippet", "")))
        or "(no text content)"
    )
    return {
        "id": message["id"],
        "sender": header("from", 320, "(unknown sender)"),
        "recipient": header("to", 2000, "(undisclosed recipients)"),
        "subject": header("subject", 1000),
        "date": header("date", 100),
        "body": body[:20_000],
        "attachments": _attachments(payload),
        "received_at": received_time(message),
    }
