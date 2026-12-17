"""Tests for pruning uploads/transcriptions older than max_age_days."""

import os
import time
from datetime import datetime, timedelta
from types import SimpleNamespace

from sqlmodel import Session, select

from app.jobs import jobs
from app.models.audio_model import Audio


def _age(path, days):
    """Backdate a file's mtime by ``days`` so cleanup treats it as old."""
    moment = time.time() - days * 86_400
    os.utime(path, (moment, moment))


def test_rm_old_files_removes_only_old_files(isolated_dirs):
    uploads, transcriptions = isolated_dirs

    old_upload = uploads / "old.webm"
    old_output = transcriptions / "old.vtt"
    new_upload = uploads / "new.webm"
    new_output = transcriptions / "new.vtt"
    for path in (old_upload, old_output, new_upload, new_output):
        path.write_bytes(b"x")

    _age(old_upload, 8)
    _age(old_output, 8)

    jobs.rm_old_files(uploads, 7)
    jobs.rm_old_files(transcriptions, 7)

    assert not old_upload.exists()
    assert not old_output.exists()
    assert new_upload.exists()
    assert new_output.exists()


def test_rm_old_files_keeps_files_at_the_boundary(isolated_dirs):
    uploads, _ = isolated_dirs

    # Just under the cutoff must survive; only strictly older files are removed.
    fresh_upload = uploads / "fresh.webm"
    fresh_upload.write_bytes(b"x")
    _age(fresh_upload, 6)

    jobs.rm_old_files(uploads, 7)

    assert fresh_upload.exists()


def test_prune_job_removes_old_files_and_db_rows(isolated_dirs, test_engine, monkeypatch):
    uploads, transcriptions = isolated_dirs
    monkeypatch.setattr(jobs, "get_settings", lambda: SimpleNamespace(max_age_days=7))

    old_upload = uploads / "old.webm"
    old_upload.write_bytes(b"x")
    _age(old_upload, 8)
    new_upload = uploads / "new.webm"
    new_upload.write_bytes(b"x")

    old_time = datetime.now() - timedelta(days=8)
    with Session(test_engine) as session:
        old_audio = Audio(filename="old.mp3", created_at=old_time)
        new_audio = Audio(filename="new.mp3")
        session.add(old_audio)
        session.add(new_audio)
        session.commit()
        old_id, new_id = old_audio.id, new_audio.id

    jobs.prune_old_files_job()

    assert not old_upload.exists()
    assert new_upload.exists()

    with Session(test_engine) as session:
        remaining = {audio.id for audio in session.exec(select(Audio)).all()}
    assert remaining == {new_id}


def test_prune_job_uses_configured_max_age(isolated_dirs, test_engine, monkeypatch):
    uploads, _ = isolated_dirs
    monkeypatch.setattr(jobs, "get_settings", lambda: SimpleNamespace(max_age_days=30))

    upload = uploads / "two_weeks_old.webm"
    upload.write_bytes(b"x")
    _age(upload, 14)

    jobs.prune_old_files_job()

    # With a 30 day retention a two week old file must survive.
    assert upload.exists()
