# app/core/config.py
from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
BASE_DIR = PROJECT_ROOT / "backend"

APP_DIR = PROJECT_ROOT / "backend" / "app"
UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "transcriptions"
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)


class Settings(BaseSettings):
    model_size: str = "small"
    device: str = "cuda"
    compute_type: str = "int8_float16"
    debug: bool = False
    # Absolute so the file location does not depend on the working directory:
    # alembic is run from app/ while the service runs from backend/, and a
    # relative sqlite path would resolve to two different files.
    database_url: str = f"sqlite:///{BASE_DIR / 'voicenotes.db'}"
    # Uploaded audio and transcriptions are kept for this many days; the
    # scheduled cleanup job prunes older files.
    max_age_days: int = 7

    model_config = SettingsConfigDict(env_file=f"{PROJECT_ROOT}/.env")

    @field_validator("device")
    @classmethod
    def device_must_be_gpu(cls, value: str) -> str:
        # Transcription on CPU chokes the processor for minutes per file, so
        # the service only runs on CUDA devices ("cuda", "cuda:0", ...).
        if not value.startswith("cuda"):
            raise ValueError(
                f"voicenotes requires a CUDA device, got DEVICE={value!r}; "
                "use 'cuda' or 'cuda:<index>'"
            )
        return value


@lru_cache
def get_settings():
    return Settings()
