from app.config import DB_NAME,DB_PASSWORD,DB_PORT,DB_HOST,DB_USER


import psycopg
from psycopg.rows import DictRow, dict_row


def get_connection() -> psycopg.Connection[DictRow]:
    return psycopg.Connection[DictRow].connect(
        dbname=DB_NAME,
        password=DB_PASSWORD,
        user=DB_USER,
        host=DB_HOST,
        port=DB_PORT,
        row_factory=dict_row,
        connect_timeout=5,
    )



