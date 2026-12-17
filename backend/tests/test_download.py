"""Tests for GET /api/v1/download/{filename}: path sanitization and file serving."""

import asyncio

import pytest
from fastapi import HTTPException

from app.routers.audio_router import download_transcription


def test_download_returns_file(client, isolated_dirs):
    _, transcriptions = isolated_dirs
    (transcriptions / "result.txt").write_text("hello transcript")
    response = client.get("/api/v1/download/result.txt")
    assert response.status_code == 200
    assert response.text == "hello transcript"
    assert "result.txt" in response.headers.get("content-disposition", "")


def test_download_missing_file(client, isolated_dirs):
    response = client.get("/api/v1/download/nope.txt")
    assert response.status_code == 404


def test_download_encoded_traversal(client, isolated_dirs):
    # httpx keeps %2E%2E encoded on the wire; the server decodes it to ".."
    # before routing, so the endpoint's guard must reject it.
    response = client.get("/api/v1/download/%2E%2E")
    assert response.status_code == 404
    # "File not found" comes from the endpoint; the router's 404 says "Not Found"
    assert response.json()["detail"] == "File not found"


@pytest.mark.parametrize("bad_name", ["..", ".", "a/..", "../../etc/passwd"])
def test_download_rejects_special_names(isolated_dirs, bad_name):
    # Unit level: bypass HTTP client path normalization and call the endpoint
    # function directly with adversarial names.
    with pytest.raises(HTTPException) as exc_info:
        asyncio.run(download_transcription(bad_name))
    assert exc_info.value.status_code == 404
