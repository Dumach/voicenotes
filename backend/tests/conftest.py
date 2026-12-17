"""Shared fixtures for the voicenotes backend tests."""

import io
import wave
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.jobs import jobs
from app.main import app
from app.routers import audio_router


@pytest.fixture
def isolated_dirs(tmp_path, monkeypatch):
    """Point the upload/transcription directories at a temporary location so
    tests never touch the real uploads/ and transcriptions/ folders."""
    uploads = tmp_path / "uploads"
    transcriptions = tmp_path / "transcriptions"
    uploads.mkdir()
    transcriptions.mkdir()
    for module in (audio_router, jobs):
        monkeypatch.setattr(module, "UPLOAD_DIR", uploads)
        monkeypatch.setattr(module, "OUTPUT_DIR", transcriptions)
    return uploads, transcriptions


@pytest.fixture
def client(isolated_dirs):
    # No context manager: the lifespan scheduler is not needed for endpoint
    # tests and would accumulate jobs across TestClient instances.
    return TestClient(app)


@pytest.fixture
def audio_bytes():
    """A tiny valid WAV file (0.1 s of silence) that passes the PyAV probe."""
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(16000)
        wav_file.writeframes(b"\x00\x00" * 1600)
    return buf.getvalue()


@pytest.fixture(scope="session")
def video_only_bytes(tmp_path_factory):
    """A tiny WebM containing a video stream but no audio stream."""
    import av
    import numpy as np

    path = tmp_path_factory.mktemp("media") / "videoonly.webm"
    container = av.open(str(path), "w")
    stream = container.add_stream("libvpx-vp9", rate=25)
    stream.width, stream.height, stream.pix_fmt = 64, 64, "yuv420p"
    image = np.zeros((64, 64, 3), dtype=np.uint8)
    for _ in range(5):
        for packet in stream.encode(av.VideoFrame.from_ndarray(image, format="rgb24")):
            container.mux(packet)
    for packet in stream.encode():
        container.mux(packet)
    container.close()
    return path.read_bytes()


@pytest.fixture
def mock_whisper(monkeypatch):
    """Replace the real faster-whisper CLI call with an instant fake that
    produces the output file the endpoint expects."""
    from app.services.whisper_service import WhisperTranscriber

    calls = []

    async def fake_whisper_cli(
        self,
        audio_path,
        output_dir,
        with_timestamps,
        task="transcribe",
        output_format="vtt",
        device=None,
    ):
        calls.append(
            {
                "audio_path": Path(audio_path),
                "output_format": output_format,
                "output_dir": Path(output_dir),
                "with_timestamps": with_timestamps,
            }
        )
        output = Path(output_dir) / f"{Path(audio_path).stem}.{output_format}"
        output.write_text("fake transcription")
        return 0, "", ""

    monkeypatch.setattr(WhisperTranscriber, "whisper_cli", fake_whisper_cli)
    return calls
