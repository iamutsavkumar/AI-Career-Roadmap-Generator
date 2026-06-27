"""
Database engine, session factory, and declarative base for SQLAlchemy.
Uses SQLite as configured in app.config.settings.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import settings

# SQLite requires this connect_arg when used with multiple threads (FastAPI default)
connect_args = {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    echo=False,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """
    FastAPI dependency that yields a database session and
    guarantees it is closed after the request completes.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Create all tables defined on Base's metadata.
    Imported and called once at application startup.
    """
    # Import models here so they register with Base.metadata before create_all.
    # Order matters only for readability here -- SQLAlchemy resolves FK
    # dependencies via metadata regardless of import order.
    from app.models import user as user_model  # noqa: F401
    from app.models import resume as resume_model  # noqa: F401
    from app.models import roadmap as roadmap_model  # noqa: F401
    from app.models import skill_progress as skill_progress_model  # noqa: F401
    from app.models import interview_session as interview_session_model  # noqa: F401
    from app.models import chat_message as chat_message_model  # noqa: F401
    Base.metadata.create_all(bind=engine)
