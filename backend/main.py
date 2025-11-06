# backend/main.py
from fastapi import FastAPI, UploadFile,File
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import shutil
import whisper

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or ["http://127.0.0.1:5173"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Path to the built frontend files
dist_path = Path(__file__).resolve().parent.parent / "frontend" / "dist"

# Mount the dist directory at /notes
app.mount("/notes", StaticFiles(directory=dist_path, html=True), name="notes")

# Serve index.html for any subpaths under /notes (Vue Router history mode)
@app.get("/notes/{full_path:path}")
async def serve_vue_app(full_path: str):
    index_file = dist_path / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return {"error": "Vue build not found. Run 'npm run build' first."}

UPLOAD_DIR = Path(__file__).resolve().parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

model = whisper.load_model("turbo")

@app.post("/upload-audio")
async def upload_audio(file: UploadFile = File(...)):
    file_path = UPLOAD_DIR / file.filename
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    print(f"Transcribing audio file: {file_path.absolute()}")

    result = model.transcribe(str(file_path))
    text = result["text"].strip()

    return {"filename": file.filename, "transcription": text}

# async def transcribe(file_path: str):
#     import whisper

#     model = whisper.load_model("turbo")
#     audio = whisper.load_audio(file_path)
#     result = model.transcribe(audio)
#     return result["text"]