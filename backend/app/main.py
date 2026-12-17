from contextlib import asynccontextmanager

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import PROJECT_ROOT, get_settings
from app.core.logger import logger
from app.core.migrations import run_migrations
from app.jobs.jobs import prune_old_files_job
from app.routers import audio_router

settings = get_settings()

scheduler = BackgroundScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up...")
    logger.info("Running alembic upgrade head...")
    run_migrations()
    logger.info("Migrations finished")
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

# Serve the built frontend as low-priority routes with SPA fallback, so
# client-side routes (e.g. /audio) fall back to index.html. Skip when the
# frontend has not been built yet so the API still starts (and tests do
# not fail).
dist_path = PROJECT_ROOT / "frontend" / "dist"
if dist_path.exists():
    app.frontend("/", directory=dist_path)
else:
    logger.warning(f"Frontend build not found at {dist_path}; run 'npm run build'")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
