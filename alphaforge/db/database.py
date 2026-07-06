"""SQLAlchemy engine/session helpers."""

from collections.abc import Generator
from pathlib import Path

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from alphaforge.config.settings import get_settings
from alphaforge.db.models import Base


def _ensure_sqlite_parent(database_url: str) -> None:
    if not database_url.startswith("sqlite:///"):
        return
    raw_path = database_url.removeprefix("sqlite:///")
    if raw_path and raw_path != ":memory:":
        Path(raw_path).parent.mkdir(parents=True, exist_ok=True)


def create_db_engine(database_url: str | None = None) -> Engine:
    """Create a SQLAlchemy engine for SQLite or PostgreSQL."""

    url = database_url or get_settings().database_url
    _ensure_sqlite_parent(url)
    connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
    return create_engine(url, pool_pre_ping=True, connect_args=connect_args)


def init_db(engine: Engine | None = None) -> None:
    """Create database tables if they do not exist."""

    db_engine = engine or create_db_engine()
    Base.metadata.create_all(bind=db_engine)


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Create a session factory bound to an engine."""

    return sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def get_session() -> Generator[Session, None, None]:
    """FastAPI dependency yielding a database session."""

    engine = create_db_engine()
    init_db(engine)
    session_factory = create_session_factory(engine)
    with session_factory() as session:
        yield session


def check_database_connection(engine: Engine | None = None) -> bool:
    """Return True when a simple database query succeeds."""

    db_engine = engine or create_db_engine()
    try:
        with db_engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except Exception:
        return False
