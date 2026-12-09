"""Business logic for appointment booking, rescheduling, and cancellation.

Concurrency safety:
    Booking and rescheduling acquire row-level locks (SELECT ... FOR UPDATE)
    on the target StaffMember and Patient rows within the same database
    transaction before checking availability and writing the Appointment.
"""

import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import and_, select
from sqlalchemy.orm import Session, selectinload

from app.models.appointment import Appointment, AppointmentStatus
from app.models.clinic import Service, StaffMember, WorkSchedule
from app.models.patient import Patient


class AppointmentError(Exception):
    """Base error for appointment business rule violations."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def _normalize_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise AppointmentError("Datetime must be timezone-aware", 422)
    return dt.astimezone(timezone.utc)


def _validate_slot(
    db: Session,
    *,
    staff: StaffMember,
    patient: Patient,
    service: Service,
    start_utc: datetime,
    exclude_appointment_id: uuid.UUID | None = None,
) -> datetime:
    """Validate all scheduling rules and return computed end_at (UTC)."""
    if not service.is_active:
        raise AppointmentError("Service is not active", 400)
    if not staff.is_active:
        raise AppointmentError("Staff member is not active", 400)
    if all(s.id != service.id for s in staff.services):
        raise AppointmentError(
            "Staff member does not provide the selected service", 400
        )

    now_utc = datetime.now(timezone.utc)
    if start_utc <= now_utc:
        raise AppointmentError("Cannot book an appointment in the past", 400)

    end_utc = start_utc + timedelta(minutes=service.default_duration_minutes)

    if start_utc.date() != end_utc.date():
        raise AppointmentError(
            "Appointment cannot span across midnight", 400
        )

    schedule = db.scalar(
        select(WorkSchedule).where(
            WorkSchedule.staff_member_id == staff.id,
            WorkSchedule.day_of_week == start_utc.weekday(),
        )
    )
    if schedule is None:
        raise AppointmentError(
            "Staff member does not work on the selected day", 400
        )

    start_t = start_utc.time().replace(tzinfo=None)
    end_t = end_utc.time().replace(tzinfo=None)
    if start_t < schedule.open_time or end_t > schedule.close_time:
        raise AppointmentError(
            "Appointment falls outside staff working hours", 400
        )

    if schedule.break_start is not None and schedule.break_end is not None:
        if start_t < schedule.break_end and end_t > schedule.break_start:
            raise AppointmentError(
                "Appointment overlaps with staff break", 400
            )

    staff_conflict_stmt = select(Appointment.id).where(
        Appointment.staff_member_id == staff.id,
        Appointment.status == AppointmentStatus.CONFIRMED,
        Appointment.start_at < end_utc,
        Appointment.end_at > start_utc,
    )
    patient_conflict_stmt = select(Appointment.id).where(
        Appointment.patient_id == patient.id,
        Appointment.status == AppointmentStatus.CONFIRMED,
        Appointment.start_at < end_utc,
        Appointment.end_at > start_utc,
    )
    if exclude_appointment_id is not None:
        staff_conflict_stmt = staff_conflict_stmt.where(
            Appointment.id != exclude_appointment_id
        )
        patient_conflict_stmt = patient_conflict_stmt.where(
            Appointment.id != exclude_appointment_id
        )

    if db.scalar(staff_conflict_stmt) is not None:
        raise AppointmentError(
            "Staff member already has a confirmed appointment in this slot",
            409,
        )
    if db.scalar(patient_conflict_stmt) is not None:
        raise AppointmentError(
            "Patient already has a confirmed appointment in this slot",
            409,
        )

    return end_utc


def book_appointment(
    db: Session,
    *,
    patient_id: uuid.UUID,
    staff_member_id: uuid.UUID,
    service_id: uuid.UUID,
    start_at: datetime,
) -> Appointment:
    """Book a new appointment using row-level locks on staff and patient."""
    start_utc = _normalize_utc(start_at)

    # Lock StaffMember then Patient in a consistent order to serialize concurrent bookings.
    staff = db.scalar(
        select(StaffMember)
        .options(selectinload(StaffMember.services))
        .where(StaffMember.id == staff_member_id)
        .with_for_update()
    )
    if staff is None:
        raise AppointmentError("Staff member not found", 404)

    patient = db.scalar(
        select(Patient)
        .where(Patient.id == patient_id)
        .with_for_update()
    )
    if patient is None:
        raise AppointmentError("Patient not found", 404)

    service = db.get(Service, service_id)
    if service is None:
        raise AppointmentError("Service not found", 404)

    end_utc = _validate_slot(
        db,
        staff=staff,
        patient=patient,
        service=service,
        start_utc=start_utc,
    )

    appointment = Appointment(
        patient_id=patient.id,
        staff_member_id=staff.id,
        service_id=service.id,
        start_at=start_utc,
        end_at=end_utc,
        status=AppointmentStatus.CONFIRMED,
    )
    db.add(appointment)
    db.commit()
    db.refresh(appointment)
    return appointment


def reschedule_appointment(
    db: Session,
    *,
    appointment_id: uuid.UUID,
    start_at: datetime,
) -> Appointment:
    """Reschedule a confirmed appointment, revalidating availability."""
    start_utc = _normalize_utc(start_at)

    appointment = db.scalar(
        select(Appointment)
        .where(Appointment.id == appointment_id)
        .with_for_update()
    )
    if appointment is None:
        raise AppointmentError("Appointment not found", 404)
    if appointment.status == AppointmentStatus.CANCELLED:
        raise AppointmentError("Cannot reschedule a cancelled appointment", 400)

    staff = db.scalar(
        select(StaffMember)
        .options(selectinload(StaffMember.services))
        .where(StaffMember.id == appointment.staff_member_id)
        .with_for_update()
    )
    patient = db.scalar(
        select(Patient)
        .where(Patient.id == appointment.patient_id)
        .with_for_update()
    )
    service = db.get(Service, appointment.service_id)
    if staff is None or patient is None or service is None:
        raise AppointmentError("Related clinic record not found", 404)

    end_utc = _validate_slot(
        db,
        staff=staff,
        patient=patient,
        service=service,
        start_utc=start_utc,
        exclude_appointment_id=appointment.id,
    )

    appointment.start_at = start_utc
    appointment.end_at = end_utc
    db.commit()
    db.refresh(appointment)
    return appointment


def cancel_appointment(
    db: Session, *, appointment: Appointment
) -> Appointment:
    """Cancel an appointment so it no longer blocks availability."""
    if appointment.status == AppointmentStatus.CANCELLED:
        return appointment
    appointment.status = AppointmentStatus.CANCELLED
    db.commit()
    db.refresh(appointment)
    return appointment


def get_appointment(
    db: Session, appointment_id: uuid.UUID
) -> Appointment | None:
    """Return an appointment by UUID or None."""
    return db.get(Appointment, appointment_id)


def list_appointments(
    db: Session,
    *,
    patient_id: uuid.UUID | None = None,
    staff_member_id: uuid.UUID | None = None,
    status: AppointmentStatus | None = None,
) -> list[Appointment]:
    """List appointments with optional patient, staff, and status filters."""
    conditions = []
    if patient_id is not None:
        conditions.append(Appointment.patient_id == patient_id)
    if staff_member_id is not None:
        conditions.append(Appointment.staff_member_id == staff_member_id)
    if status is not None:
        conditions.append(Appointment.status == status)

    stmt = select(Appointment).order_by(Appointment.start_at)
    if conditions:
        stmt = stmt.where(and_(*conditions))
    return list(db.scalars(stmt).all())
