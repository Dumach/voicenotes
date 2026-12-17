"""Tests that a hung transcription is killed after the timeout and the
semaphore is released so later uploads are not blocked forever."""

import asyncio
from pathlib import Path

from app.services import whisper_service

FORM_DATA = {"language": "hu", "include_timestamps": "false"}


def _upload(client, name, audio_bytes):
    return client.post(
        "/api/v1/audios",
        files={"file": (name, audio_bytes, "audio/mpeg")},
        data=FORM_DATA,
    )


def test_timeout_kills_hung_process(client, isolated_dirs, audio_bytes, monkeypatch):
    killed = {"count": 0}

    class HangingProcess:
        returncode = None

        async def communicate(self):
            await asyncio.sleep(3600)  # hangs until wait_for cancels it

        def kill(self):
            killed["count"] += 1

        async def wait(self):
            pass

    async def fake_exec(*command, **kwargs):
        return HangingProcess()

    monkeypatch.setattr(whisper_service.asyncio, "create_subprocess_exec", fake_exec)
    monkeypatch.setattr(whisper_service, "TRANSCRIBE_TIMEOUT_SECONDS", 0.1)

    response = _upload(client, "meeting.mp3", audio_bytes)
    assert response.status_code == 500
    assert "timed out" in response.json()["detail"].lower()
    assert killed["count"] == 1


def test_semaphore_released_after_timeout(
    client, isolated_dirs, audio_bytes, monkeypatch
):
    # The whole point of the timeout: one stuck process must not queue every
    # later upload. After the timeout fires, the next upload must succeed.
    class HangingProcess:
        returncode = None

        async def communicate(self):
            await asyncio.sleep(3600)

        def kill(self):
            pass

        async def wait(self):
            pass

    class SucceedingProcess:
        returncode = 0

        def __init__(self, output_path):
            self._output_path = output_path

        async def communicate(self):
            self._output_path.write_text("fake transcription")
            return b"", b""

    calls = {"n": 0}

    async def fake_exec(*command, **kwargs):
        calls["n"] += 1
        if calls["n"] == 1:
            return HangingProcess()
        return SucceedingProcess(Path(command[command.index("-o") + 1]))

    monkeypatch.setattr(whisper_service.asyncio, "create_subprocess_exec", fake_exec)
    monkeypatch.setattr(whisper_service, "TRANSCRIBE_TIMEOUT_SECONDS", 0.1)

    assert (
        _upload(client, "a.mp3", audio_bytes).status_code == 500
    )  # hangs, then killed
    assert (
        _upload(client, "b.mp3", audio_bytes).status_code == 200
    )  # semaphore was released
