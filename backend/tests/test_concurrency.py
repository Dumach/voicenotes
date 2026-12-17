"""Tests that GPU transcription is serialized: only one at a time."""

import asyncio
from pathlib import Path

import httpx
import pytest
from httpx import ASGITransport

from app.main import app
from app.services import whisper_service

FORM_DATA = {"language": "hu", "include_timestamps": "false"}


@pytest.fixture
def overlap_tracker(monkeypatch):
    """Fake the faster-whisper subprocess so we can track how many
    transcriptions run simultaneously."""
    state = {"calls": 0, "active": 0, "max_active": 0}

    class FakeProcess:
        returncode = 0

        def __init__(self, output_path):
            self._output_path = output_path

        async def communicate(self):
            state["active"] += 1
            state["max_active"] = max(state["max_active"], state["active"])
            await asyncio.sleep(
                0.3
            )  # hold the "GPU" long enough for overlap to be observable
            state["active"] -= 1
            self._output_path.write_text("fake transcription")
            return b"", b""

    async def fake_exec(*command, **kwargs):
        state["calls"] += 1
        output_path = Path(command[command.index("-o") + 1])
        return FakeProcess(output_path)

    # Patch through the service module so the real semaphore code path runs.
    monkeypatch.setattr(whisper_service.asyncio, "create_subprocess_exec", fake_exec)
    return state


def _post_two_uploads(audio_bytes):
    """Fire two uploads concurrently through the real ASGI app."""

    async def run():
        transport = ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
            return await asyncio.gather(
                ac.post(
                    "/api/v1/audios",
                    files={"file": ("a.mp3", audio_bytes, "audio/mpeg")},
                    data=FORM_DATA,
                ),
                ac.post(
                    "/api/v1/audios",
                    files={"file": ("b.mp3", audio_bytes, "audio/mpeg")},
                    data=FORM_DATA,
                ),
            )

    return asyncio.run(run())


def test_concurrent_transcriptions_are_serialized(
    overrides, isolated_dirs, overlap_tracker, audio_bytes
):
    first, second = _post_two_uploads(audio_bytes)
    assert first.status_code == 200
    assert second.status_code == 200
    assert overlap_tracker["calls"] == 2
    # the semaphore must keep the two transcriptions from overlapping
    assert overlap_tracker["max_active"] == 1


def test_without_semaphore_transcriptions_overlap(
    overrides, isolated_dirs, overlap_tracker, audio_bytes, monkeypatch
):
    # Control: with the semaphore relaxed, the same two requests do overlap.
    # This proves the previous test isn't passing merely because the requests
    # never run concurrently in the first place.
    monkeypatch.setattr(whisper_service, "TRANSCRIBE_SEMAPHORE", asyncio.Semaphore(10))
    first, second = _post_two_uploads(audio_bytes)
    assert first.status_code == 200
    assert second.status_code == 200
    assert overlap_tracker["calls"] == 2
    assert overlap_tracker["max_active"] == 2
