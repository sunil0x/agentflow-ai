from pathlib import Path

from app.database.migrate import pending_migrations


def test_pending_migrations_are_unapplied_files_in_name_order():
    files = [Path("003_c.sql"), Path("001_a.sql"), Path("002_b.sql")]

    assert pending_migrations(files, {"001_a.sql"}) == [Path("002_b.sql"), Path("003_c.sql")]
