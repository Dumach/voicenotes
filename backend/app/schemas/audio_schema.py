import uuid

from pydantic import BaseModel, Field


class UploadAudioRequest(BaseModel):
    """Optional metadata sent with the audio upload."""

    language: str = Field(
        "hu", description="Language code, e.g. 'en', 'hu', 'de'"
    )
    include_timestamps: bool = Field(
        False, description="Include timestamps in transcription output"
    )


class AudioResponse(BaseModel):
    """Response returned after audio upload/transcription."""

    audio_id: uuid.UUID
    download_url: str
