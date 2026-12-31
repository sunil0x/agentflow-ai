"""Queries behind the dashboard's email pages."""

from app.database.connection import get_connection

# `label` is the category to show: the user's correction, or else the prediction.
COLUMNS = """
    *,
    COALESCE(corrected_category, category) AS label,
    COALESCE(reclassified_at, created_at) AS classified_at
"""


def _filters(category, priority, review_status, provider, search):
    conditions, params = [], []
    if category:
        conditions.append("COALESCE(corrected_category, category) = %s")
        params.append(category)
    if priority:
        conditions.append("priority = %s")
        params.append(priority)
    if review_status:
        conditions.append("review_status = %s")
        params.append(review_status)
    if provider:
        conditions.append("provider = %s")
        params.append(provider)
    if search:
        # Escaped so that % and _ are searched for literally.
        escaped = search.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        conditions.append("(sender ILIKE %s OR subject ILIKE %s OR body ILIKE %s)")
        params += [f"%{escaped}%"] * 3
    where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    return where, params


SORTS = {
    "received": "COALESCE(received_at, created_at)",
    "classified": "COALESCE(reclassified_at, created_at)",
}


def search_emails(
    *,
    category=None,
    priority=None,
    review_status=None,
    provider=None,
    search=None,
    sort="received",
    limit=25,
    offset=0,
):
    """Return one page of emails, newest first, and the total number of matches."""
    where, params = _filters(category, priority, review_status, provider, search)
    with get_connection() as conn:
        total = conn.execute(
            f"SELECT count(*) AS total FROM classifications {where}", params
        ).fetchone()["total"]
        rows = conn.execute(
            f"""
            SELECT {COLUMNS}, left(body, 200) AS preview FROM classifications {where}
            ORDER BY {SORTS[sort]} DESC, id DESC
            LIMIT %s OFFSET %s
            """,
            [*params, limit, offset],
        ).fetchall()
    return rows, total


def count_emails():
    sql = """
        SELECT
            count(*) AS total,
            count(*) FILTER (WHERE label = 'work') AS work,
            count(*) FILTER (WHERE label = 'personal') AS personal,
            count(*) FILTER (WHERE label = 'promotional') AS promotional,
            count(*) FILTER (WHERE label = 'spam') AS spam,
            count(*) FILTER (WHERE review_status = 'need_review') AS need_review
        FROM (
            SELECT review_status, COALESCE(corrected_category, category) AS label
            FROM classifications
        ) AS labelled
    """
    with get_connection() as conn:
        return conn.execute(sql).fetchone()


def usage_stats():
    """Return emails per provider and model, and how many emails still fail."""
    usage_sql = """
        SELECT provider, model, count(*) AS emails,
            round(avg(latency_ms))::int AS average_latency_ms
        FROM classifications
        GROUP BY provider, model
        ORDER BY emails DESC, provider, model
    """
    # A failed email that was classified later is no longer a failure.
    failed_sql = """
        SELECT count(*) AS failed FROM classification_failures AS f
        WHERE NOT EXISTS (
            SELECT 1 FROM classifications AS c
            WHERE c.gmail_message_id = f.gmail_message_id
        )
    """
    with get_connection() as conn:
        return {
            "usage": conn.execute(usage_sql).fetchall(),
            "failed": conn.execute(failed_sql).fetchone()["failed"],
        }


def get_email(email_id):
    with get_connection() as conn:
        return conn.execute(
            f"SELECT {COLUMNS} FROM classifications WHERE id = %s", (email_id,)
        ).fetchone()


def correct_category(email_id, category):
    """Save the user's category. Choosing the predicted one removes the correction."""
    sql = f"""
        UPDATE classifications
        SET corrected_category = NULLIF(%s, category), review_status = 'accepted'
        WHERE id = %s
        RETURNING {COLUMNS}
    """
    with get_connection() as conn:
        return conn.execute(sql, (category, email_id)).fetchone()


def set_review_status(email_id, review_status):
    sql = f"""
        UPDATE classifications SET review_status = %s WHERE id = %s RETURNING {COLUMNS}
    """
    with get_connection() as conn:
        return conn.execute(sql, (review_status, email_id)).fetchone()


def replace_prediction(
    email_id,
    *,
    category,
    priority,
    confidence,
    summary,
    suggested_reply,
    review_status,
    provider,
    model,
    latency_ms,
):
    """Store a new prediction. The user's own category, if any, is kept."""
    sql = f"""
        UPDATE classifications
        SET category = %s, priority = %s, confidence = %s, summary = %s,
            suggested_reply = %s, provider = %s, model = %s, latency_ms = %s,
            corrected_category = NULLIF(corrected_category, %s),
            review_status = CASE
                WHEN corrected_category IS NULL THEN %s ELSE 'accepted'
            END,
            reclassified_at = now()
        WHERE id = %s
        RETURNING {COLUMNS}
    """
    params = (
        category, priority, confidence, summary,
        suggested_reply, provider, model, latency_ms,
        category, review_status, email_id,
    )
    with get_connection() as conn:
        return conn.execute(sql, params).fetchone()
