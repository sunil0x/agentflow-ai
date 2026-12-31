from psycopg.types.json import Jsonb

from app.database.connection import get_connection


def save_classification(
    *,
    sender,
    recipient,
    subject,
    date,
    body,
    category,
    priority,
    confidence,
    summary,
    suggested_reply,
    review_status,
    provider,
    model,
    gmail_message_id=None,
    attachments=(),
    received_at=None,
    latency_ms=None,
):
    sql = """
        INSERT INTO classifications (
            sender, recipient, subject, date, body,
            category, priority, confidence, summary, suggested_reply,
            review_status, provider, model, gmail_message_id, attachments,
            received_at, latency_ms
        )
        VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
        )
        RETURNING *
    """
    params = (
        sender, recipient, subject, date, body,
        category, priority, confidence, summary, suggested_reply,
        review_status, provider, model, gmail_message_id, Jsonb(list(attachments)),
        received_at, latency_ms,
    )
    with get_connection() as conn:
        row = conn.execute(sql, params).fetchone()
    assert row is not None  # INSERT ... RETURNING always yields a row
    return row


def classified_gmail_ids(message_ids: list[str]) -> set[str]:
    """Return which of these Gmail messages already have a classification."""
    sql = "SELECT gmail_message_id FROM classifications WHERE gmail_message_id = ANY(%s)"
    with get_connection() as conn:
        rows = conn.execute(sql, (message_ids,)).fetchall()
    return {row["gmail_message_id"] for row in rows}


def list_history(limit=20, offset=0):
    # Newest email first. Typed-in emails have no received time.
    sql = """
        SELECT * FROM classifications
        ORDER BY COALESCE(received_at, created_at) DESC, id DESC
        LIMIT %s OFFSET %s
    """
    with get_connection() as conn:
        return conn.execute(sql, (limit, offset)).fetchall()


def get_by_id(classification_id):
    sql = "SELECT * FROM classifications WHERE id = %s"
    with get_connection() as conn:
        return conn.execute(sql, (classification_id,)).fetchone()