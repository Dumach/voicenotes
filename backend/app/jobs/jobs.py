from pathlib import Path
from app.core.config import OUTPUT_DIR, UPLOAD_DIR
from app.core.logger import logger


def clear_uploads_job():
    logger.info(f"Running job: {clear_uploads_job.__name__} Clearing uploads")
    rmfiles(UPLOAD_DIR)
    rmfiles(OUTPUT_DIR)


def rmfiles(dir: Path):
    import os

    for filename in os.listdir(dir):
        file_path = os.path.join(dir, filename)
        try:
            if os.path.isfile(file_path) and not os.path.islink(file_path):
                os.unlink(file_path)
        except Exception as e:
            logger.error(f"Error deleting {file_path}: {e}")
