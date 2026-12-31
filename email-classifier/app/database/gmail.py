from datetime import datetime

from app.database.connection import get_connection


def save_account(email: str, refresh_token: bytes) -> None:
    """Store the connected account, replacing any earlier one."""
    sql = """
        INSERT INTO gmail_accounts (id, email, refresh_token)
        VALUES (1, %s, %s)
        ON CONFLICT (id) DO UPDATE
        SET email = EXCLUDED.email,
            refresh_token = EXCLUDED.refresh_token,
            connected_at = now(),
            -- Reconnecting the same account keeps its place; another one starts fresh.
            synced_at = CASE
                WHEN gmail_accounts.email = EXCLUDED.email THEN gmail_accounts.synced_at
            END,
            last_sync_at = CASE
                WHEN gmail_accounts.email = EXCLUDED.email THEN gmail_accounts.last_sync_at
            END,
            last_sync_error = NULL
    """
    with get_connection() as conn:
        conn.execute(sql, (email, refresh_token))


def get_account():
    sql = """
        SELECT email, refresh_token, connected_at, synced_at, last_sync_at, last_sync_error
        FROM gmail_accounts
    """
    with get_connection() as conn:
        return conn.execute(sql).fetchone()


def delete_account() -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM gmail_accounts")


def save_sync_result(error: str | None) -> None:
    """Remember how the latest sync ended. After an error, the last good time stays."""
    sql = """
        UPDATE gmail_accounts
        SET last_sync_error = %(error)s,
            last_sync_at = CASE
                WHEN %(error)s::text IS NULL THEN now() ELSE last_sync_at
            END
    """
    with get_connection() as conn:
        conn.execute(sql, {"error": error})


def record_failure(message_id: str, provider: str, reason: str) -> None:
    sql = """
        INSERT INTO classification_failures (gmail_message_id, provider, reason)
        VALUES (%s, %s, %s)
        ON CONFLICT (gmail_message_id) DO UPDATE
        SET provider = EXCLUDED.provider,
            reason = EXCLUDED.reason,
            attempts = classification_failures.attempts + 1,
            last_failed_at = now()
    """
    with get_connection() as conn:
        conn.execute(sql, (message_id, provider, reason))


def save_synced_at(email: str, synced_at: datetime) -> None:
    # The email check matters if another account was connected during the sync.
    sql = "UPDATE gmail_accounts SET synced_at = %s WHERE email = %s"
    with get_connection() as conn:
        conn.execute(sql, (synced_at, email))
