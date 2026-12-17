"""Smoke test: the app starts with its lifespan (scheduler wiring)."""

from fastapi.testclient import TestClient

from app.main import app


def test_app_startup_runs_lifespan(overrides):
    # The context manager triggers lifespan: the cleanup scheduler must
    # start and stop cleanly around the app run.
    with TestClient(app) as client:
        response = client.get("/api/v1/audios")
        assert response.status_code == 200
