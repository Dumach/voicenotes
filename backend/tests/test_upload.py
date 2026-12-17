"""Tests for POST /api/v1/audios: filename sanitization and media validation."""

import uuid


def test_upload_valid_audio(client, isolated_dirs, mock_whisper, audio_bytes):
    uploads, transcriptions = isolated_dirs
    response = client.post(
        "/api/v1/audios",
        files={"file": ("meeting.mp3", audio_bytes, "audio/mpeg")},
        data={"language": "hu", "include_timestamps": "true"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["download_url"].startswith("/api/v1/download/")
    # the response carries the id of the created database row
    assert uuid.UUID(body["audio_id"])

    saved = list(uploads.iterdir())
    assert len(saved) == 1
    assert saved[0].name.endswith("_meeting.mp3")

    outputs = list(transcriptions.iterdir())
    assert len(outputs) == 1
    assert outputs[0].suffix == ".vtt"
    assert mock_whisper[0]["output_format"] == "vtt"


def test_upload_stores_transcription_filename(
    client, isolated_dirs, mock_whisper, audio_bytes
):
    _, transcriptions = isolated_dirs
    response = client.post(
        "/api/v1/audios",
        files={"file": ("meeting.mp3", audio_bytes, "audio/mpeg")},
        data={"language": "hu", "include_timestamps": "false"},
    )
    assert response.status_code == 200

    audio_id = response.json()["audio_id"]
    fetched = client.get(f"/api/v1/audio/{audio_id}").json()
    assert fetched["transcription_filename"].endswith(".txt")
    assert (transcriptions / fetched["transcription_filename"]).exists()


def test_upload_sanitizes_traversal_filename(
    client, isolated_dirs, mock_whisper, audio_bytes
):
    uploads, _ = isolated_dirs
    response = client.post(
        "/api/v1/audios",
        files={"file": ("../../evil.mp3", audio_bytes, "audio/mpeg")},
        data={"language": "hu", "include_timestamps": "false"},
    )
    assert response.status_code == 200

    saved = list(uploads.iterdir())
    assert len(saved) == 1
    # only the basename survives; no directory components, no escape
    assert saved[0].name.endswith("_evil.mp3")
    assert saved[0].parent == uploads


def test_upload_rejects_filename_without_basename(
    client, isolated_dirs, mock_whisper, audio_bytes
):
    # "/" has no basename, so the sanitization guard must reject it
    response = client.post(
        "/api/v1/audios",
        files={"file": ("/", audio_bytes, "audio/mpeg")},
        data={"language": "hu", "include_timestamps": "false"},
    )
    assert response.status_code == 400
    assert mock_whisper == []


def test_upload_rejects_unreadable_file(client, isolated_dirs, mock_whisper):
    uploads, _ = isolated_dirs
    response = client.post(
        "/api/v1/audios",
        files={"file": ("notes.txt", b"just some text, not media", "text/plain")},
        data={"language": "hu", "include_timestamps": "false"},
    )
    assert response.status_code == 400
    assert "megnyitható" in response.json()["detail"]
    # transcription was never attempted and the bad file did not linger
    assert mock_whisper == []
    assert list(uploads.iterdir()) == []


def test_upload_rejects_video_without_audio(
    client, isolated_dirs, mock_whisper, video_only_bytes
):
    uploads, _ = isolated_dirs
    response = client.post(
        "/api/v1/audios",
        files={"file": ("videoonly.webm", video_only_bytes, "video/webm")},
        data={"language": "hu", "include_timestamps": "false"},
    )
    assert response.status_code == 400
    assert "hangsáv" in response.json()["detail"]
    # transcription was never attempted and the bad file did not linger
    assert mock_whisper == []
    assert list(uploads.iterdir()) == []
