import shutil
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

from sqlmodel import Session, select
from app.core.config import OUTPUT_DIR, UPLOAD_DIR, Settings, get_settings
from app.core.logger import logger
from app.services.whisper_service import WhisperTranscriber
from app.core.db import get_session
from app.models.audio_model import Audio, AudioUpdate
from app.schemas.audio_schema import AudioResponse

router = APIRouter(prefix="/api", tags=["audio"])
transcriber = WhisperTranscriber(model_size="small")


@router.get("/audios", response_model=list[Audio])
async def list_audios(
    session: Annotated[Session, Depends(get_session)], offset: int = 0, limit: int = 20
):
    return session.exec(select(Audio).offset(offset).limit(limit)).all()


@router.get("/audio/{audio_id}", response_model=Audio)
async def get_audio(
    session: Annotated[Session, Depends(get_session)], audio_id: uuid.UUID
):
    audio = session.get(Audio, audio_id)
    if not audio:
        raise HTTPException(status_code=404, detail="Audio not found")
    return audio


@router.patch("/audio/{audio_id}", response_model=Audio)
async def update_audio(
    session: Annotated[Session, Depends(get_session)],
    audio_id: uuid.UUID,
    audio: AudioUpdate,
):
    db_audio = session.get(Audio, audio_id)
    if not db_audio:
        raise HTTPException(status_code=404, detail="Audio not found")
    audio_data = audio.model_dump(exclude_unset=True)
    db_audio.sqlmodel_update(audio_data)
    session.add(db_audio)
    session.commit()
    session.refresh(db_audio)
    return db_audio


@router.delete("/audios/{audio_id}")
def delete_audio(
    session: Annotated[Session, Depends(get_session)], audio_id: uuid.UUID
):
    audio = session.get(Audio, audio_id)
    if not audio:
        raise HTTPException(status_code=404, detail="Audio not found")
    session.delete(audio)
    session.commit()
    return {"ok": True}


@router.post("/audios", response_model=AudioResponse)
async def create_audio(
    settings: Annotated[Settings, Depends(get_settings)],
    session: Annotated[Session, Depends(get_session)],
    file: UploadFile = File(...),
    language: str = Form("en"),
    include_timestamps: bool = Form(False),
):
    # Save to db
    audio = Audio(
        filename=file.filename,
        language=language,
        include_timestamps=include_timestamps,
    )
    session.add(audio)
    session.commit()
    session.refresh(audio)

    # Save uploaded file
    fs_file_name = f"{audio.id}_{audio.filename}"
    audio_path = UPLOAD_DIR / fs_file_name

    with open(audio_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Do transcription
    logger.info(f"Transcribing audio file: {audio_path.absolute()}")

    # Transcribe
    output_format = "vtt" if include_timestamps else "txt"
    model = WhisperTranscriber(settings.model_size, language)
    code, _, _ = await model.whisper_cli(
        audio_path, output_format=output_format, output_dir=OUTPUT_DIR
    )

    if code != 0:
        raise HTTPException(status_code=500, detail="Error transcription failed")

    # Find generated transcription file
    output_file = next(OUTPUT_DIR.glob(f"{audio_path.stem}*.{output_format}"), None)

    if not output_file:
        raise HTTPException(status_code=500, detail="Output file not found")

    logger.debug(f"Download path is: /download/{output_file.name}")
    return AudioResponse(download_url=f"/api/download/{output_file.name}")


@router.get("/download/{filename}")
async def download_transcription(filename: str):
    audio_path = OUTPUT_DIR / filename

    if not audio_path.exists():
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(audio_path, filename=filename)
