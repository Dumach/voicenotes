import logging
import sys
from logging.handlers import RotatingFileHandler

from app.core.config import PROJECT_ROOT, get_settings

settings = get_settings()


# Get logger
logger = logging.getLogger()

# Create formatter
formatter = logging.Formatter(fmt="%(asctime)s - %(levelname)s - %(message)s")

# Create handlers
stream_handler = logging.StreamHandler(sys.stdout)
log_dir = PROJECT_ROOT / "backend" / "logs"
log_dir.mkdir(exist_ok=True)
file_handler = RotatingFileHandler(
    log_dir / "app.log",
    maxBytes=1024 * 1024,
    backupCount=5,
    encoding="utf-8",
)

# Set formatters
stream_handler.setFormatter(formatter)
file_handler.setFormatter(formatter)

# Add handlers to the logger
# logger.handlers = [stream_handler, file_handler]
logger.handlers = [file_handler]

# Set log-level
logger.setLevel(logging.DEBUG if settings.debug else logging.INFO)
