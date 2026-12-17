from contextlib import asynccontextmanager

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import PROJECT_ROOT, get_settings
from app.core.logger import logger
from app.core.migrations import run_migrations
from app.jobs.jobs import prune_old_files_job
from app.routers import audio_router

settings = get_settings()

scheduler = BackgroundScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # bring the database schema up to date before serving requests;
    # alembic is the single source of truth (no-op when already at head)
    run_migrations()
    # scheduled cleanup: prune uploads/transcriptions older than max_age_days
    scheduler.add_job(prune_old_files_job, CronTrigger(hour=22, minute=30))
    scheduler.start()
    try:
        yield  # run app
    finally:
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

app.include_router(audio_router.router)

# Serve the built frontend; skip the mount when the frontend has not been
# built yet so the API still starts (and tests do not fail).
dist_path = PROJECT_ROOT / "frontend" / "dist"
if dist_path.exists():
    app.mount("/", StaticFiles(directory=dist_path, html=True))
else:
    logger.warning(f"Frontend build not found at {dist_path}; run 'npm run build'")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
