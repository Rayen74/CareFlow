"""API endpoints for administrative patient profiles."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import require_role
from app.db.session import get_db
from app.models.user import Role, User
from app.schemas.patient import PatientRead, PatientUpdate
from app.services import patient_service

router = APIRouter(prefix="/patients", tags=["patients"])

admin_or_receptionist = require_role(Role.ADMIN, Role.RECEPTIONIST)


@router.get("/me", response_model=PatientRead)
def get_my_patient_profile(
    db: Session = Depends(get_db),
    current: User = Depends(require_role(Role.PATIENT)),
):
    """Return the authenticated patient's own profile."""
    patient = patient_service.get_by_user_id(db, current.id)
    if patient is None:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, "Patient profile not found"
        )
    return patient


@router.patch("/me", response_model=PatientRead)
def update_my_patient_profile(
    data: PatientUpdate,
    db: Session = Depends(get_db),
    current: User = Depends(require_role(Role.PATIENT)),
):
    """Update the authenticated patient's own profile."""
    patient = patient_service.get_by_user_id(db, current.id)
    if patient is None:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, "Patient profile not found"
        )
    return patient_service.update_patient(db, patient, data)


@router.get("", response_model=list[PatientRead])
def list_patients(
    db: Session = Depends(get_db),
    _: User = Depends(admin_or_receptionist),
):
    """List all patient profiles (ADMIN/RECEPTIONIST)."""
    return patient_service.list_patients(db)


@router.get("/{patient_id}", response_model=PatientRead)
def get_patient(
    patient_id: uuid.UUID,
    db: Session = Depends(get_db),
    _: User = Depends(admin_or_receptionist),
):
    """Get a patient profile by ID (ADMIN/RECEPTIONIST)."""
    patient = patient_service.get_by_id(db, patient_id)
    if patient is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Patient not found")
    return patient


@router.patch("/{patient_id}", response_model=PatientRead)
def update_patient(
    patient_id: uuid.UUID,
    data: PatientUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(admin_or_receptionist),
):
    """Update a patient profile by ID (ADMIN/RECEPTIONIST)."""
    patient = patient_service.get_by_id(db, patient_id)
    if patient is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Patient not found")
    return patient_service.update_patient(db, patient, data)
