"""Tests for pruning uploads/transcriptions older than max_age_days."""

import os
import time
from types import SimpleNamespace

from app.jobs import jobs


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


def test_prune_job_removes_old_files(isolated_dirs, monkeypatch):
    uploads, _ = isolated_dirs
    monkeypatch.setattr(jobs, "get_settings", lambda: SimpleNamespace(max_age_days=7))

    old_upload = uploads / "old.webm"
    old_upload.write_bytes(b"x")
    _age(old_upload, 8)
    new_upload = uploads / "new.webm"
    new_upload.write_bytes(b"x")

    jobs.prune_old_files_job()

    assert not old_upload.exists()
    assert new_upload.exists()


def test_prune_job_uses_configured_max_age(isolated_dirs, monkeypatch):
    uploads, _ = isolated_dirs
    monkeypatch.setattr(jobs, "get_settings", lambda: SimpleNamespace(max_age_days=30))

    upload = uploads / "two_weeks_old.webm"
    upload.write_bytes(b"x")
    _age(upload, 14)

    jobs.prune_old_files_job()

    # With a 30 day retention a two week old file must survive.
    assert upload.exists()
