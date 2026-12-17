"""Tests for applying the alembic migration chain on startup."""

import sqlite3

import pytest
from alembic.config import Config
from alembic.script import ScriptDirectory
from fastapi.testclient import TestClient

from app.core.config import APP_DIR, get_settings
from app.core.migrations import run_migrations
from app.main import app


@pytest.fixture
def scratch_db(tmp_path, monkeypatch):
    """Point the settings at a throwaway database.

    env.py reads the URL from get_settings(), so the cached settings must
    be cleared for the redirect to take effect. Clearing again on teardown
    leaves the cache empty, so later tests re-read the real environment.
    """
    db_path = tmp_path / "migrations.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_path}")
    get_settings.cache_clear()
    yield db_path
    get_settings.cache_clear()


def _tables(db_path):
    con = sqlite3.connect(db_path)
    try:
        return {
            row[0]
            for row in con.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
    finally:
        con.close()


def _current_head():
    cfg = Config(str(APP_DIR / "alembic.ini"))
    return ScriptDirectory.from_config(cfg).get_current_head()


def test_run_migrations_creates_full_schema(scratch_db):
    run_migrations()

    assert {"audio", "alembic_version"} <= _tables(scratch_db)

    con = sqlite3.connect(scratch_db)
    try:
        columns = {row[1] for row in con.execute("PRAGMA table_info(audio)")}
        # final schema after the whole chain: file_path was dropped by
        # 27a5339d35b5 and transcription_filename added by b3f2c91d4a78
        assert "transcription_filename" in columns
        assert "file_path" not in columns
        version = con.execute("SELECT version_num FROM alembic_version").fetchone()[0]
    finally:
        con.close()

    assert version == _current_head()


def test_run_migrations_is_idempotent(scratch_db):
    run_migrations()
    run_migrations()  # already at head: must not raise

    assert {"audio", "alembic_version"} <= _tables(scratch_db)


def test_lifespan_applies_migrations(scratch_db):
    # entering the TestClient context runs the app lifespan, which is
    # where run_migrations() is wired in
    with TestClient(app):
        pass

    assert scratch_db.exists()
    assert {"audio", "alembic_version"} <= _tables(scratch_db)
