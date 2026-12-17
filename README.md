# VoiceNotes

VoiceNotes is a self-hosted web app that turns audio and video recordings into
text notes. Upload (or drag & drop) a file, pick the language and whether to
include timestamps, and the backend transcribes it with faster-whisper on the
GPU, offering the result as a downloadable `.txt`/`.vtt` file.

- **Backend:** FastAPI + SQLModel (SQLite) with Alembic migrations; transcription
  runs as a faster-whisper CLI subprocess so VRAM is released after every
  request; files older than 7 days are pruned daily.
- **Frontend:** Vue 3 + vue-router + Tailwind CSS, built with Vite and served
  by the backend.

## TODO

## Frontend:
 - [x] Add option to show timestamps on transcription
 - [x] Add button to download as a text file
 - [x] Add tailwind

## Backend:
 - [x] Rewrite to use whisper with subshell 
 - [x] Add option to download as a text file
 - [x] Add pydantic models
