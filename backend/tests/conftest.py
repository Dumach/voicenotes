"""Shared fixtures for the voicenotes backend tests."""

import io
import wave
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, Session, create_engine

from app.core import db
from app.jobs import jobs
from app.main import app
from app.core.db import get_session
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
def test_engine(tmp_path, monkeypatch):
    """A fresh SQLite database for every test, also used by the cleanup job."""
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}")
    SQLModel.metadata.create_all(engine)
    monkeypatch.setattr(db, "engine", engine)
    yield engine
    engine.dispose()


@pytest.fixture
def overrides(isolated_dirs, test_engine):
    """Route every dependency on the database session to the test engine."""

    def override_get_session():
        with Session(test_engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session
    yield
    app.dependency_overrides.clear()


@pytest.fixture
def client(overrides):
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
        task="transcribe",
        output_format="vtt",
        device=None,
    ):
        calls.append(
            {
                "audio_path": Path(audio_path),
                "output_format": output_format,
                "output_dir": Path(output_dir),
            }
        )
        output = Path(output_dir) / f"{Path(audio_path).stem}.{output_format}"
        output.write_text("fake transcription")
        return 0, "", ""

    monkeypatch.setattr(WhisperTranscriber, "whisper_cli", fake_whisper_cli)
    return calls
