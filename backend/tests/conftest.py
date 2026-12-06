"""Shared pytest fixtures.

Utility:
    Gives every test an isolated, in-memory SQLite database and an HTTP test
    client wired to it, so tests are fast and need no running PostgreSQL.

What it provides:
    - Environment defaults set BEFORE the app is imported (settings are read
      at import time).
    - db: a fresh database session with all tables created, dropped afterwards.
    - client: a FastAPI TestClient whose `get_db` dependency uses that session.
    - make_user: helper that inserts a user with a given role.
    - auth_header: helper that logs in and returns the Authorization header.
    - admin_headers: ready-to-use header of an administrator.
"""

import os

os.environ.setdefault("DATABASE_URL", "sqlite://")
os.environ.setdefault("SECRET_KEY", "test-secret-key-test-secret-key-1234")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401
from app.db.session import Base, get_db
from app.main import app
from app.models.user import Role
from app.services import user_service


@pytest.fixture()
def db():
    """Provide an isolated in-memory database session."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    with Session() as session:
        yield session
    Base.metadata.drop_all(engine)


@pytest.fixture()
def client(db):
    """Provide a test client that uses the test database."""
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app)
    app.dependency_overrides.clear()


def make_user(db, email, role, password="Password123!"):
    """Insert a user directly through the service layer."""
    return user_service.create_user(
        db, email=email, full_name="Test User", password=password, role=role
    )


def auth_header(client, email, password="Password123!"):
    """Log in and return the `Authorization: Bearer ...` header."""
    r = client.post("/auth/login", data={"username": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture()
def admin_headers(client, db):
    """Authorization header of a freshly created administrator."""
    make_user(db, "admin@test.com", Role.ADMIN)
    return auth_header(client, "admin@test.com")