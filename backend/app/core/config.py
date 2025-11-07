# app/core/config.py
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
print(UPLOAD_DIR)
OUTPUT_DIR = BASE_DIR / "transcriptions"
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

load_dotenv(BASE_DIR.parent / ".env")

MODEL_SIZE: str = os.getenv("MODEL_SIZE") or "small"
DEVICE: str = os.getenv("DEVICE") or "cpu"
DEBUG: bool = True if os.getenv("DEBUG") == "True" else False