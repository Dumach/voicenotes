# app/models/audio_models.py
from typing import Optional

from pydantic import BaseModel, Field


class UploadAudioRequest(BaseModel):
    """Optional metadata sent with the audio upload."""

    language: Optional[str] = Field(
        "hu", description="Language code, e.g. 'en', 'hu', 'de'"
    )
    include_timestamps: Optional[bool] = Field(
        False, description="Include timestamps in transcription output"
    )


class AudioResponse(BaseModel):
    """Response returned after audio upload/transcription."""

    download_url: str
