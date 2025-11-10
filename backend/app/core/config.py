# app/core/config.py
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
BASE_DIR = PROJECT_ROOT / "backend"

APP_DIR = PROJECT_ROOT / "backend" / "app"
UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "transcriptions"
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

class Settings(BaseSettings):
    model_size: str
    device: str
    debug: bool
    database_url: str="sqlite:///voicenotes.db"

    model_config = SettingsConfigDict(env_file=f"{PROJECT_ROOT}/.env")


@lru_cache
def get_settings():
    return Settings()
