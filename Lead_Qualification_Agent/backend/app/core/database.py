"""
database.py — SQLAlchemy engine, session factory, and base model setup.

All database interactions flow through the `get_db()` dependency injected
into FastAPI route handlers. The engine is created once at startup.
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator

from app.core.config import settings

# SQLite engine — check_same_thread=False needed for SQLite with FastAPI
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False},
    echo=settings.debug,  # Log SQL in debug mode
)

# Session factory — sessions are created per-request and closed after
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for all ORM models
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency that provides a database session per request.
    Automatically closes session after request completes (or fails).
    
    Usage:
        @router.get("/items")
        def get_items(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables() -> None:
    """Create all tables defined in ORM models. Called at application startup."""
    # Import all models here to ensure they are registered with Base.metadata
    from app.models import lead, qualification, score, conversation, escalation, followup  # noqa: F401
    Base.metadata.create_all(bind=engine)
