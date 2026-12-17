"""Apply the alembic migration chain from within the app.

Alembic stays the single source of truth for the schema; this module only
drives ``alembic upgrade head`` programmatically so the service brings its
database up to date on startup (see the lifespan in app/main.py). The CLI
flow (``cd app && uv run alembic upgrade head``) keeps working unchanged.
"""

from alembic import command
from alembic.config import Config

from app.core.config import APP_DIR

ALEMBIC_INI = APP_DIR / "alembic.ini"


def run_migrations() -> None:
    """Upgrade the database to alembic head; no-op when already current."""
    cfg = Config(str(ALEMBIC_INI))
    # env.py loads the ini's logging config for CLI runs; when driven from
    # the app, logging is already set up (root logger -> logs/app.log) and
    # must not be reconfigured.
    cfg.attributes["skip_logging_config"] = True
    command.upgrade(cfg, "head")
