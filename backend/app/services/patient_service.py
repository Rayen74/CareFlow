"""Business logic for administrative patient profiles."""

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.patient import Patient
from app.schemas.patient import PatientUpdate


def get_by_id(db: Session, patient_id: uuid.UUID) -> Patient | None:
    """Return a patient profile by UUID or None."""
    return db.get(Patient, patient_id)


def get_by_user_id(db: Session, user_id: uuid.UUID) -> Patient | None:
    """Return a patient profile by User UUID or None."""
    return db.scalar(select(Patient).where(Patient.user_id == user_id))


def list_patients(db: Session) -> list[Patient]:
    """Return all patient profiles ordered by creation time."""
    return list(
        db.scalars(select(Patient).order_by(Patient.created_at)).all()
    )


def update_patient(
    db: Session, patient: Patient, data: PatientUpdate
) -> Patient:
    """Partially update a patient's administrative profile."""
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(patient, field, value)
    db.commit()
    db.refresh(patient)
    return patient
