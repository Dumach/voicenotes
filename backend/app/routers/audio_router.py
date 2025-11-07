from fastapi import APIRouter, UploadFile, File, Form, HTTPException
import shutil
import uuid

from fastapi.responses import FileResponse

from typing import Annotated
from fastapi import Depends
from app.core.config import get_settings, Settings

from app.services.whisper_service import WhisperTranscriber
from app.core.config import UPLOAD_DIR, OUTPUT_DIR
from app.core.logger import logger
from app.models.audio_models import AudioResponse

router = APIRouter()
transcriber = WhisperTranscriber(model_size="small")


@router.post("/upload-audio", response_model=AudioResponse)
async def upload_audio(
    settings: Annotated[Settings, Depends(get_settings)],
    file: UploadFile = File(...),
    language: str = Form("en"),
    include_timestamps: bool = Form(False),
):
    # Save uploaded file
    file_id = uuid.uuid4().hex
    audio_path = UPLOAD_DIR / f"{file_id}_{file.filename}"
    with open(audio_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    logger.info(f"Transcribing audio file: {audio_path.absolute()}")

    # Choose output format
    output_format = "vtt" if include_timestamps else "txt"

    # Transcribe
    model = WhisperTranscriber(settings.model_size, language)
    code, stdout, stderr = await model.whisper_cli(
        str(audio_path), output_format=output_format, output_dir=str(OUTPUT_DIR)
    )

    if code != 0:
        raise HTTPException(status_code=500, detail="Error transcription failed")

    # Find generated transcription file
    output_file = next(OUTPUT_DIR.glob(f"{audio_path.stem}*.{output_format}"), None)
    if not output_file:
        raise HTTPException(status_code=500, detail="Output file not found")

    logger.debug(f"/download/{output_file.name}")
    return AudioResponse(download_url=f"/download/{output_file.name}")


@router.get("/download/{filename}")
async def download_transcription(filename: str):
    audio_path = OUTPUT_DIR / filename
    if not audio_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(audio_path, filename=filename)
