"""FastAPI application entry point.

Creates the FastAPI app, configures CORS so the frontend can call the API from
the browser, registers all routers, and exposes health-check endpoints used by
developers, Docker and the CI pipeline.

Run with: uvicorn app.main:app --reload
"""

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api import appointments, auth, clinic, patients, users
from app.db.session import get_db

app = FastAPI(title="FlowCare API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1|192\.168\.\d+\.\d+|10\.\d+\.\d+\.\d+)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(clinic.router)
app.include_router(patients.router)
app.include_router(appointments.router)


@app.get("/health")
def health():
    """Liveness probe: returns ok if the API process is running."""
    return {"status": "ok"}


@app.get("/health/db")
def health_db(db: Session = Depends(get_db)):
    """Readiness probe: runs a trivial query to verify the database connection."""
    db.execute(text("SELECT 1"))
    return {"database": "ok"}