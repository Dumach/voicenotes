import whisper
from pathlib import Path

UPLOAD_DIR = Path(__file__).resolve().parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

file_path = UPLOAD_DIR / "abc123.mp3"
abs_file_path = file_path.absolute()
print(abs_file_path)


model = whisper.load_model("turbo")

audio = whisper.load_audio(abs_file_path)

result = model.transcribe(audio)

print(result["text"])