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
            END
    """
    with get_connection() as conn:
        conn.execute(sql, (email, refresh_token))


def get_account():
    sql = "SELECT email, refresh_token, connected_at, synced_at FROM gmail_accounts"
    with get_connection() as conn:
        return conn.execute(sql).fetchone()


def save_synced_at(email: str, synced_at: datetime) -> None:
    # The email check matters if another account was connected during the sync.
    sql = "UPDATE gmail_accounts SET synced_at = %s WHERE email = %s"
    with get_connection() as conn:
        conn.execute(sql, (synced_at, email))
