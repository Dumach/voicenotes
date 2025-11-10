import shutil
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

from sqlmodel import Session
from app.core.config import OUTPUT_DIR, UPLOAD_DIR, Settings, get_settings
from app.core.logger import logger
from app.services.whisper_service import WhisperTranscriber
from app.core.db import get_session
from app.models.audio_model import Audio
from app.schemas.audio_schema import AudioResponse, UploadAudioRequest

router = APIRouter(prefix="/api", tags=["audio"])
transcriber = WhisperTranscriber(model_size="small")


@router.post("/upload-audio", response_model=AudioResponse)
async def upload_audio(
    settings: Annotated[Settings, Depends(get_settings)],
    session: Annotated[Session, Depends(get_session)],
    file: UploadFile = File(...),
    language: str = Form("en"),
    include_timestamps: bool = Form(False),
):
    # Save to db
    audio = Audio(
        filename=file.filename,
        file_path="",
        language = language,
        include_timestamps = include_timestamps
    )
    session.add(audio)
    session.commit()
    session.refresh(audio)

    # Save uploaded file
    fs_file_name = f"{audio.id}_{audio.filename}"
    audio_path = UPLOAD_DIR / fs_file_name
    audio.file_path = str(audio_path.resolve())
    
    with open(audio_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    session.commit()
    session.refresh(audio)

    logger.info(f"Transcribing audio file: {audio_path.absolute()}")

    # Choose output format
    output_format = "vtt" if include_timestamps else "txt"

    # Transcribe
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
