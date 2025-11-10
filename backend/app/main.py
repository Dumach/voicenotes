from contextlib import asynccontextmanager

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import get_settings, PROJECT_ROOT
from app.jobs.jobs import clear_uploads_job
from app.routers import audio_router

settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # initialize db
    yield  # run app
    # close connections
    scheduler.shutdown()


app = FastAPI(
    lifespan=lifespan,
    debug=settings.debug,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
    openapi_url="/openapi.json" if settings.debug else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or ["http://127.0.0.1:5173"]
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# app.include_router(notes_router.router)
app.include_router(audio_router.router)

app.mount("/", StaticFiles(directory=PROJECT_ROOT / "frontend" / "dist", html=True))

scheduler = BackgroundScheduler()
trigger = CronTrigger(hour=22, minute=30)
scheduler.add_job(clear_uploads_job, trigger)
scheduler.start()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
