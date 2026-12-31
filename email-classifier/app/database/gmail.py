from app.database.connection import get_connection


def save_account(email: str, refresh_token: bytes) -> None:
    """Store the connected account, replacing any earlier one."""
    sql = """
        INSERT INTO gmail_accounts (id, email, refresh_token)
        VALUES (1, %s, %s)
        ON CONFLICT (id) DO UPDATE
        SET email = EXCLUDED.email,
            refresh_token = EXCLUDED.refresh_token,
            connected_at = now()
    """
    with get_connection() as conn:
        conn.execute(sql, (email, refresh_token))


def get_account():
    sql = "SELECT email, refresh_token, connected_at FROM gmail_accounts"
    with get_connection() as conn:
        return conn.execute(sql).fetchone()
