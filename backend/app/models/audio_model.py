from datetime import datetime
from sqlmodel import Field, SQLModel
import uuid


class Audio(SQLModel, table=True):    
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    filename: str
    file_path: str
    language: str = Field(
        "hu", description="Language code, e.g. 'en', 'hu', 'de'"
    )
    include_timestamps: bool = Field(
        False, description="Include timestamps in transcription output"
    )
    created_at: datetime = Field(default_factory=datetime.now)
