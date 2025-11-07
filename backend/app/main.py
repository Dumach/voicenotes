from contextlib import asynccontextmanager
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import shutil
import subprocess
import shlex
import uuid
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.jobs.jobs import clear_uploads_job
from app.core.config import DEBUG, UPLOAD_DIR, OUTPUT_DIR, MODEL_SIZE, DEVICE
from app.routers import audio_router

app = FastAPI(debug=DEBUG)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or ["http://127.0.0.1:5173"]
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(audio_router.router)

scheduler = BackgroundScheduler()
trigger = CronTrigger(hour=22, minute=30)
scheduler.add_job(clear_uploads_job, trigger)
scheduler.start()

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    scheduler.shutdown()


# Path to the built frontend files
dist_path = Path(__file__).resolve().parent.parent.parent / "frontend" / "dist"

# Mount the dist directory at /notes
app.mount("/notes", StaticFiles(directory=dist_path, html=True), name="notes")


# Serve index.html for any subpaths under /notes (Vue Router history mode)
@app.get("/notes/{full_path:path}")
async def serve_vue_app(full_path: str):
    index_file = dist_path / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    raise HTTPException(
        status_code=500, detail="Vue build not found. Run 'npm run build' first."
    )


# @app.post("/upload-audio")
# async def upload_audio(
#     file: UploadFile = File(...),
#     language: str = Form("Hungarian"),
#     include_timestamps: bool = Form(False),
# ):
#     # Save uploaded file
#     file_id = uuid.uuid4().hex
#     file_path = UPLOAD_DIR / f"{file_id}_{file.filename}"
#     with open(file_path, "wb") as buffer:
#         shutil.copyfileobj(file.file, buffer)

#     if DEBUG:
#         print(f"Transcribing audio file: {file_path.absolute()}")

#     # Choose output format
#     output_format = "vtt" if include_timestamps else "txt"

#     # Transcribe
#     result = whisper_cli(
#         str(file_path),
#         model=MODEL_SIZE,
#         language=language,
#         output_format=output_format,
#         device=DEVICE,
#     )

#     if result.returncode != 0:
#         if DEBUG:
#             print(result.stderr)
#         raise HTTPException(
#             status_code=500, detail=f"Transcription failed: {result.stderr}"
#         )

#     # Find generated transcription file
#     output_file = next(OUTPUT_DIR.glob(f"{file_path.stem}*.{output_format}"), None)
#     if not output_file:
#         raise HTTPException(
#             status_code=500, detail=f"Output file not found: {output_file}"
#         )

#     if DEBUG:
#         print(f"/download/{output_file.name}")
#     return {
#         "filename": file.filename,
#         "transcription_path": output_file.name,
#         "download_url": f"/download/{output_file.name}",
#     }


# @app.get("/download/{filename}")
# async def download_transcription(filename: str):
#     file_path = OUTPUT_DIR / filename
#     if not file_path.exists():
#         raise HTTPException(status_code=404, detail="File not found")
#     return FileResponse(file_path, filename=filename)


# # Transcribe from cli
# def whisper_cli(
#     file_path: str,
#     model="small",
#     language="Hungarian",
#     task="transcribe",
#     output_format="vtt",
#     device="cpu",
# ):
#     """_summary_

#     Args:
#             file_path (str): _description_
#             model (str, optional): _description_. Defaults to "small".
#             language (str, optional): _description_. Defaults to "Hungarian".
#             task (str, optional): _description_. Defaults to "transcribe".
#             output_format (str, optional): _description_. Defaults to "vtt".
#             device (str, optional): Sets the device which the model is loaded on to, eg: cuda. Defaults to "cpu".

#     Returns:
#             _type_: _description_
#     """
#     command = [
#         "../.venv/bin/whisper",
#         file_path,
#         "--model",
#         model,
#         "--language",
#         language,
#         "--task",
#         task,
#         "--output_format",
#         output_format,
#         "--output_dir",
#         str(OUTPUT_DIR),
#         "--device",
#         device,
#     ]
#     command_str = shlex.join(command)
#     if DEBUG:
#         print(f"Running: {command_str}")
#     return subprocess.run(command, capture_output=True, text=True)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
