# app/models/audio_models.py
from pydantic import BaseModel


class AudioTranscriptionResponse(BaseModel):
    filename: str
    transcription: str
