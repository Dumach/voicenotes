import uuid
from datetime import datetime

from pydantic import NaiveDatetime
from sqlmodel import Field, SQLModel


class Audio(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    filename: str
    language: str = Field("hu", description="Language code, e.g. 'en', 'hu', 'de'")
    include_timestamps: bool = Field(
        False, description="Include timestamps in transcription output"
    )
    created_at: NaiveDatetime = Field(default_factory=datetime.now)
    transcription_filename: str | None = Field(
        default=None, description="Name of the generated transcription file"
    )


class AudioUpdate(SQLModel):
    language: str | None = None
    include_timestamps: bool | None = None
