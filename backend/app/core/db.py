from sqlmodel import Session, create_engine

from app.core.config import get_settings

settings = get_settings()

# if database_url is empty, then uses sqlite
engine = create_engine(settings.database_url, echo=settings.debug)


def get_session():
    """Dependency for FastAPI routes."""
    with Session(engine) as session:
        yield session
