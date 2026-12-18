import shutil
import uuid
from pathlib import Path
from typing import Annotated

import av
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

from app.core.config import OUTPUT_DIR, UPLOAD_DIR, Settings, get_settings
from app.core.logger import logger
from app.schemas.audio_schema import AudioResponse
from app.services.whisper_service import WhisperTranscriber

router = APIRouter(prefix="/api/v1", tags=["audio"])


def _validate_media(audio_path: Path) -> None:
    """Reject files that are not readable media or have no audio stream.

    Best-effort: the saved file is removed when validation fails so invalid
    uploads do not linger on disk.
    """
    try:
        with av.open(str(audio_path)) as container:
            has_audio = bool(container.streams.audio)
    except av.FFmpegError:
        audio_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=400,
            detail="A fájl nem megnyitható: nem támogatott médiumformátum",
        ) from None

    if not has_audio:
        audio_path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail="A feltöltött fájlban nincs hangsáv")


@router.post("/audio", response_model=AudioResponse)
async def create_audio(
    settings: Annotated[Settings, Depends(get_settings)],
    file: UploadFile = File(...),
    language: str = Form("hu"),
    include_timestamps: bool = Form(False),
):
    # Sanitize the filename: only the basename survives, no directory
    # components, so a crafted name cannot escape the upload directory.
    safe_name = Path(file.filename or "").name
    if not safe_name:
        raise HTTPException(status_code=400, detail="Érvénytelen fájlnév")

    # Save uploaded file
    audio_id = uuid.uuid4()
    fs_file_name = f"{audio_id}_{safe_name}"
    audio_path = UPLOAD_DIR / fs_file_name

    with open(audio_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Validate the media before spending GPU time on it
    _validate_media(audio_path)

    # Do transcription
    logger.info(f"Transcribing audio file: {audio_path.absolute()}")

    output_format = "vtt" if include_timestamps else "txt"
    model = WhisperTranscriber(settings.model_size, language)
    code, _, stderr = await model.whisper_cli(
        audio_path,
        output_format=output_format,
        output_dir=OUTPUT_DIR,
        with_timestamps=include_timestamps,
    )

    logger.info(f"Transcription finished for audio file: {audio_path.absolute()}")

    if code != 0:
        raise HTTPException(status_code=500, detail=f"Transcription failed: {stderr}")

    # The faster-whisper CLI writes exactly to the path we passed in
    output_file = OUTPUT_DIR / f"{audio_path.stem}.{output_format}"
    if not output_file.exists():
        raise HTTPException(status_code=500, detail="Output file not found")

    logger.debug(f"Download path is: /api/v1/download/{output_file.name}")
    return AudioResponse(audio_id=audio_id, download_url=f"/api/v1/download/{output_file.name}")


@router.get("/download/{filename}")
async def download_transcription(filename: str):
    # Only the basename survives, so traversal names like ".." or "a/.."
    # are rejected instead of escaping the output directory.
    safe_name = Path(filename or "").name
    if safe_name in ("", ".", ".."):
        raise HTTPException(status_code=404, detail="File not found")

    audio_path = OUTPUT_DIR / safe_name
    if not audio_path.exists():
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(audio_path, filename=safe_name)
