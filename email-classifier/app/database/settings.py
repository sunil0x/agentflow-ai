from psycopg.types.json import Jsonb

from app.database.connection import get_connection


def load_settings() -> dict:
    with get_connection() as conn:
        rows = conn.execute("SELECT key, value FROM app_settings").fetchall()
    return {row["key"]: row["value"] for row in rows}


def save_settings(changes: dict) -> None:
    sql = """
        INSERT INTO app_settings (key, value) VALUES (%s, %s)
        ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value, updated_at = now()
    """
    with get_connection() as conn:
        for key, value in changes.items():
            conn.execute(sql, (key, Jsonb(value)))
