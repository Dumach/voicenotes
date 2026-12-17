"""Tests for the timestamp-disable feature.

The faster-whisper CLI always writes SRT-style content (numbered blocks with
``start --> end`` lines) regardless of the requested output extension, so
disabling timestamps must strip that structure back down to plain text.
"""

from pathlib import Path

from app.services import whisper_service
from app.services.whisper_service import _strip_timestamps

# Mirrors the exact format faster-whisper_cli writes (see its cli.py): an
# index line, a "start --> end" line, the text, then a blank line.
SRT_CONTENT = "1\n0.00 --> 2.50\nHello world.\n\n2\n2.50 --> 5.00\nThis is a test.\n\n"
PLAIN_TEXT = "Hello world.\nThis is a test."


def _fake_cli(monkeypatch, content=SRT_CONTENT):
    """Patch the subprocess so the CLI 'writes' ``content`` to its output file."""

    class FakeProcess:
        returncode = 0

        def __init__(self, output_path):
            self._output_path = output_path

        async def communicate(self):
            self._output_path.write_text(content, encoding="utf-8")
            return b"", b""

    async def fake_exec(*command, **kwargs):
        output_path = Path(command[command.index("-o") + 1])
        return FakeProcess(output_path)

    monkeypatch.setattr(whisper_service.asyncio, "create_subprocess_exec", fake_exec)
    monkeypatch.setattr(whisper_service, "_whisper_binary", lambda: "faster-whisper")


def test_strip_timestamps_removes_index_and_timestamp_lines():
    assert _strip_timestamps(SRT_CONTENT) == PLAIN_TEXT


def test_strip_timestamps_handles_empty_content():
    assert _strip_timestamps("") == ""


def test_strip_timestamps_keeps_text_without_timestamps():
    assert _strip_timestamps("just plain text\n") == "just plain text"


def test_strip_timestamps_keeps_numeric_text():
    # a bare integer is only an index line when a timestamp line follows it;
    # transcribed text that is itself numeric must survive
    srt = "1\n0.00 --> 2.50\nHello\n\n2\n2.50 --> 5.00\n42\n\n"
    assert _strip_timestamps(srt) == "Hello\n42"


def test_upload_without_timestamps_strips_them(client, isolated_dirs, audio_bytes, monkeypatch):
    _, transcriptions = isolated_dirs
    _fake_cli(monkeypatch)

    response = client.post(
        "/api/v1/audio",
        files={"file": ("meeting.mp3", audio_bytes, "audio/mpeg")},
        data={"language": "hu", "include_timestamps": "false"},
    )
    assert response.status_code == 200

    download_name = response.json()["download_url"].rsplit("/", 1)[-1]
    assert download_name.endswith(".txt")
    content = (transcriptions / download_name).read_text(encoding="utf-8")
    assert content == PLAIN_TEXT
    assert "-->" not in content


def test_upload_with_timestamps_keeps_them(client, isolated_dirs, audio_bytes, monkeypatch):
    _, transcriptions = isolated_dirs
    _fake_cli(monkeypatch)

    response = client.post(
        "/api/v1/audio",
        files={"file": ("meeting.mp3", audio_bytes, "audio/mpeg")},
        data={"language": "hu", "include_timestamps": "true"},
    )
    assert response.status_code == 200

    download_name = response.json()["download_url"].rsplit("/", 1)[-1]
    assert download_name.endswith(".vtt")
    content = (transcriptions / download_name).read_text(encoding="utf-8")
    # timestamps are left untouched when the user keeps them
    assert content == SRT_CONTENT
    assert "-->" in content
