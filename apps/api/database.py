"""
Database configuration and connection management for SQLAlchemy.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from apps.api.config import get_settings

settings = get_settings()

# SQLAlchemy setup
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {},
    echo=settings.app_debug,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Dependency for FastAPI to get a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize the database (create all tables)."""
    from . import models
    from pathlib import Path

    if engine.dialect.name == "sqlite" and engine.url.database:
        Path(engine.url.database).parent.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)


def drop_db():
    """Drop all tables (for testing/cleanup)."""
    Base.metadata.drop_all(bind=engine)


def utc_now():
    """Store UTC in the existing timezone-naive database columns."""
    from datetime import datetime, UTC

    return datetime.now(UTC).replace(tzinfo=None)
