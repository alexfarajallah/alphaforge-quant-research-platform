"""FastAPI dependency helpers."""

from collections.abc import Generator

from sqlalchemy.orm import Session

from alphaforge.config.settings import Settings, get_settings
from alphaforge.db.database import create_db_engine, create_session_factory, init_db
from alphaforge.research.pipeline import ResearchPipeline


def settings_dependency() -> Settings:
    """Return application settings."""

    return get_settings()


def pipeline_dependency() -> ResearchPipeline:
    """Create a research pipeline for a request."""

    return ResearchPipeline()


def session_dependency() -> Generator[Session, None, None]:
    """Yield a database session."""

    engine = create_db_engine()
    init_db(engine)
    session_factory = create_session_factory(engine)
    with session_factory() as session:
        yield session
