"""Tests for the audio CRUD endpoints: list, get, patch, delete."""

import uuid

from sqlmodel import Session

from app.models.audio_model import Audio


def _make_audio(test_engine, **kwargs) -> Audio:
    audio = Audio(**kwargs)
    with Session(test_engine) as session:
        session.add(audio)
        session.commit()
        session.refresh(audio)
    return audio


def test_list_audios(client, test_engine):
    _make_audio(test_engine, filename="a.mp3")
    _make_audio(test_engine, filename="b.mp3")

    response = client.get("/api/v1/audios")
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 2
    assert {item["filename"] for item in body} == {"a.mp3", "b.mp3"}


def test_list_audios_pagination(client, test_engine):
    for i in range(3):
        _make_audio(test_engine, filename=f"{i}.mp3")

    response = client.get("/api/v1/audios", params={"offset": 0, "limit": 2})
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_audio(client, test_engine):
    audio = _make_audio(test_engine, filename="a.mp3")

    response = client.get(f"/api/v1/audio/{audio.id}")
    assert response.status_code == 200
    assert response.json()["filename"] == "a.mp3"


def test_get_missing_audio(client):
    response = client.get(f"/api/v1/audio/{uuid.uuid4()}")
    assert response.status_code == 404


def test_patch_audio(client, test_engine):
    audio = _make_audio(test_engine, filename="a.mp3", language="hu")

    response = client.patch(
        f"/api/v1/audio/{audio.id}",
        json={"language": "en", "include_timestamps": True},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["language"] == "en"
    assert body["include_timestamps"] is True


def test_patch_missing_audio(client):
    response = client.patch(f"/api/v1/audio/{uuid.uuid4()}", json={"language": "en"})
    assert response.status_code == 404


def test_delete_audio_removes_files(client, isolated_dirs, test_engine):
    uploads, transcriptions = isolated_dirs
    audio = _make_audio(
        test_engine,
        filename="a.mp3",
        transcription_filename="abc_a.mp3.txt",
    )
    audio_file = uploads / f"{audio.id}_a.mp3"
    transcription_file = transcriptions / "abc_a.mp3.txt"
    audio_file.write_bytes(b"x")
    transcription_file.write_bytes(b"x")

    response = client.delete(f"/api/v1/audios/{audio.id}")
    assert response.status_code == 200
    assert response.json() == {"ok": True}

    assert not audio_file.exists()
    assert not transcription_file.exists()
    assert client.get(f"/api/v1/audio/{audio.id}").status_code == 404


def test_delete_audio_without_transcription(client, isolated_dirs, test_engine):
    uploads, _ = isolated_dirs
    audio = _make_audio(test_engine, filename="a.mp3")
    audio_file = uploads / f"{audio.id}_a.mp3"
    audio_file.write_bytes(b"x")

    response = client.delete(f"/api/v1/audios/{audio.id}")
    assert response.status_code == 200
    assert not audio_file.exists()


def test_delete_missing_audio(client):
    response = client.delete(f"/api/v1/audios/{uuid.uuid4()}")
    assert response.status_code == 404
