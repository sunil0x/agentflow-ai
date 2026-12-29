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
):
    sql = """
        INSERT INTO classifications (
            sender, recipient, subject, date, body,
            category, priority, confidence, summary, suggested_reply,
            review_status, provider, model
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING *
    """
    params = (
        sender, recipient, subject, date, body,
        category, priority, confidence, summary, suggested_reply,
        review_status, provider, model,
    )
    with get_connection() as conn:
        row = conn.execute(sql, params).fetchone()
    assert row is not None  # INSERT ... RETURNING always yields a row
    return row


def list_history(limit=20, offset=0):
    sql = """
        SELECT * FROM classifications
        ORDER BY created_at DESC, id DESC
        LIMIT %s OFFSET %s
    """
    with get_connection() as conn:
        return conn.execute(sql, (limit, offset)).fetchall()


def get_by_id(classification_id):
    sql = "SELECT * FROM classifications WHERE id = %s"
    with get_connection() as conn:
        return conn.execute(sql, (classification_id,)).fetchone()