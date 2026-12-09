"""API endpoints for booking, listing, rescheduling, and cancelling appointments."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.appointment import Appointment, AppointmentStatus
from app.models.user import Role, User
from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentRead,
    AppointmentReschedule,
)
from app.services import appointment_service, clinic_service, patient_service

router = APIRouter(prefix="/appointments", tags=["appointments"])


def _authorize_appointment_mutation(
    db: Session, current: User, appointment: Appointment
) -> None:
    if current.role in (Role.ADMIN, Role.RECEPTIONIST):
        return
    if current.role == Role.PATIENT:
        patient = patient_service.get_by_user_id(db, current.id)
        if patient is not None and appointment.patient_id == patient.id:
            return
    raise HTTPException(status.HTTP_403_FORBIDDEN, "Insufficient permissions")


@router.post(
    "",
    response_model=AppointmentRead,
    status_code=status.HTTP_201_CREATED,
)
def book_appointment(
    data: AppointmentCreate,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    """Book an appointment (PATIENT for self, or ADMIN/RECEPTIONIST)."""
    if current.role == Role.PATIENT:
        patient = patient_service.get_by_user_id(db, current.id)
        if patient is None:
            raise HTTPException(
                status.HTTP_404_NOT_FOUND, "Patient profile not found"
            )
        if data.patient_id is not None and data.patient_id != patient.id:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN,
                "Patients can only book appointments for themselves",
            )
        target_patient_id = patient.id
    elif current.role in (Role.ADMIN, Role.RECEPTIONIST):
        if data.patient_id is None:
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_ENTITY,
                "patient_id is required when booking as staff",
            )
        target_patient_id = data.patient_id
    else:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, "Insufficient permissions"
        )

    try:
        return appointment_service.book_appointment(
            db,
            patient_id=target_patient_id,
            staff_member_id=data.staff_member_id,
            service_id=data.service_id,
            start_at=data.start_at,
        )
    except appointment_service.AppointmentError as exc:
        raise HTTPException(exc.status_code, exc.message)


@router.get("", response_model=list[AppointmentRead])
def list_appointments(
    patient_id: uuid.UUID | None = Query(None),
    staff_member_id: uuid.UUID | None = Query(None),
    status_filter: AppointmentStatus | None = Query(None, alias="status"),
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    """List appointments scoped by the caller's role."""
    if current.role == Role.PATIENT:
        patient = patient_service.get_by_user_id(db, current.id)
        if patient is None:
            return []
        return appointment_service.list_appointments(
            db, patient_id=patient.id, status=status_filter
        )
    if current.role == Role.MEDICAL_STAFF:
        staff = clinic_service.get_staff_by_user_id(db, current.id)
        if staff is None:
            return []
        return appointment_service.list_appointments(
            db, staff_member_id=staff.id, status=status_filter
        )
    return appointment_service.list_appointments(
        db,
        patient_id=patient_id,
        staff_member_id=staff_member_id,
        status=status_filter,
    )


@router.patch("/{appointment_id}/reschedule", response_model=AppointmentRead)
def reschedule_appointment(
    appointment_id: uuid.UUID,
    data: AppointmentReschedule,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    """Reschedule an appointment (owner PATIENT or ADMIN/RECEPTIONIST)."""
    appointment = appointment_service.get_appointment(db, appointment_id)
    if appointment is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Appointment not found")
    _authorize_appointment_mutation(db, current, appointment)
    try:
        return appointment_service.reschedule_appointment(
            db, appointment_id=appointment_id, start_at=data.start_at
        )
    except appointment_service.AppointmentError as exc:
        raise HTTPException(exc.status_code, exc.message)


@router.post("/{appointment_id}/cancel", response_model=AppointmentRead)
def cancel_appointment(
    appointment_id: uuid.UUID,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    """Cancel an appointment (owner PATIENT or ADMIN/RECEPTIONIST)."""
    appointment = appointment_service.get_appointment(db, appointment_id)
    if appointment is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Appointment not found")
    _authorize_appointment_mutation(db, current, appointment)
    return appointment_service.cancel_appointment(db, appointment=appointment)
