"""Database engine, session factory and declarative base.

Utility:
    Single source of truth for the database connection.

What it provides:
    - engine: the SQLAlchemy engine built from DATABASE_URL.
    - SessionLocal: factory creating database sessions.
    - Base: parent class for all ORM models; Alembic uses its metadata to
      generate migrations.
    - get_db: FastAPI dependency that opens a session per request and closes
      it afterwards, even when an error occurs.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings

engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    """Declarative base class shared by every ORM model."""


def get_db():
    """Yield a database session for the duration of one request."""
    with SessionLocal() as db:
        yield db