from pathlib import Path

from app.database.connection import get_connection

MIGRATIONS_DIR = Path(__file__).resolve().parents[2] / "migrations"


def pending_migrations(files: list[Path], applied: set[str]) -> list[Path]:
    """Return the files not yet applied, sorted by filename."""
    return sorted(
        (file for file in files if file.name not in applied),
        key=lambda file: file.name,
    )


def migrate(directory: Path = MIGRATIONS_DIR) -> list[str]:
    """Apply pending migrations and return their filenames."""
    # Leaving a `with get_connection()` block commits; an exception rolls back.
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_migrations (
                filename   TEXT PRIMARY KEY,
                applied_at TIMESTAMPTZ NOT NULL DEFAULT now()
            )
            """
        )
        rows = conn.execute("SELECT filename FROM schema_migrations").fetchall()
    applied = {row["filename"] for row in rows}

    done = []
    for path in pending_migrations(list(directory.glob("*.sql")), applied):
        # One transaction per file, so the change and its record are saved
        # together or not at all.
        with get_connection() as conn:
            conn.execute(path.read_bytes())
            conn.execute(
                "INSERT INTO schema_migrations (filename) VALUES (%s)", (path.name,)
            )
        done.append(path.name)
    return done


if __name__ == "__main__":
    names = migrate()
    for name in names:
        print(f"applied {name}")
    if not names:
        print("nothing to apply")
