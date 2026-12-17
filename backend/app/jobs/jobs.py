import os
import time
from pathlib import Path

from app.core.config import OUTPUT_DIR, UPLOAD_DIR, get_settings
from app.core.logger import logger


def prune_old_files_job():
    """Prune uploaded audio and transcriptions.

    Files older than the configured ``max_age_days`` are deleted from disk.
    """
    settings = get_settings()
    max_age_days = settings.max_age_days
    logger.info(
        f"Running job: {prune_old_files_job.__name__} (max age: {max_age_days} days)"
    )
    rm_old_files(UPLOAD_DIR, max_age_days)
    rm_old_files(OUTPUT_DIR, max_age_days)


def rm_old_files(directory: Path, max_age_days: int):
    """Delete files in ``directory`` whose mtime is older than the cutoff.

    Best-effort: a failure to remove a given file never breaks the job.
    """
    cutoff = time.time() - max_age_days * 86_400
    for filename in os.listdir(directory):
        file_path = os.path.join(directory, filename)
        try:
            if (
                os.path.isfile(file_path)
                and not os.path.islink(file_path)
                and os.stat(file_path).st_mtime < cutoff
            ):
                os.unlink(file_path)
        except OSError as e:
            logger.error(f"Error deleting {file_path}: {e}")
