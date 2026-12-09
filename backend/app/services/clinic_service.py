"""Business logic for clinic services, staff members, and work schedules."""

import uuid

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.models.clinic import Service, StaffMember, WorkSchedule
from app.models.user import Role, User
from app.schemas.clinic import (
    ServiceCreate,
    ServiceUpdate,
    StaffMemberCreate,
    StaffMemberUpdate,
    WorkScheduleUpsert,
)


class ClinicConflictError(Exception):
    """Raised on duplicate service name, duplicate staff profile, or invalid role."""


class ClinicNotFoundError(Exception):
    """Raised when a referenced service, staff member, or user does not exist."""


def list_services(db: Session, *, active_only: bool = False) -> list[Service]:
    """Return clinic services, optionally filtered to active ones."""
    stmt = select(Service).order_by(Service.name)
    if active_only:
        stmt = stmt.where(Service.is_active.is_(True))
    return list(db.scalars(stmt).all())


def get_service(db: Session, service_id: uuid.UUID) -> Service | None:
    """Return a service by UUID or None."""
    return db.get(Service, service_id)


def create_service(db: Session, data: ServiceCreate) -> Service:
    """Create a new clinic service."""
    service = Service(**data.model_dump())
    db.add(service)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ClinicConflictError("Service name already exists")
    db.refresh(service)
    return service


def update_service(
    db: Session, service: Service, data: ServiceUpdate
) -> Service:
    """Partially update a clinic service."""
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(service, field, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ClinicConflictError("Service name already exists")
    db.refresh(service)
    return service


def _resolve_services(
    db: Session, service_ids: list[uuid.UUID]
) -> list[Service]:
    if not service_ids:
        return []
    services = list(
        db.scalars(select(Service).where(Service.id.in_(service_ids))).all()
    )
    if len(services) != len(set(service_ids)):
        raise ClinicNotFoundError("One or more service_ids not found")
    return services


def list_staff(db: Session, *, active_only: bool = False) -> list[StaffMember]:
    """Return staff members with their assigned services."""
    stmt = (
        select(StaffMember)
        .options(selectinload(StaffMember.services))
        .order_by(StaffMember.created_at)
    )
    if active_only:
        stmt = stmt.where(StaffMember.is_active.is_(True))
    return list(db.scalars(stmt).all())


def get_staff(db: Session, staff_id: uuid.UUID) -> StaffMember | None:
    """Return a staff member by UUID with services loaded."""
    return db.scalar(
        select(StaffMember)
        .options(selectinload(StaffMember.services))
        .where(StaffMember.id == staff_id)
    )


def get_staff_by_user_id(
    db: Session, user_id: uuid.UUID
) -> StaffMember | None:
    """Return a staff member by their User UUID."""
    return db.scalar(
        select(StaffMember)
        .options(selectinload(StaffMember.services))
        .where(StaffMember.user_id == user_id)
    )


def create_staff(db: Session, data: StaffMemberCreate) -> StaffMember:
    """Create a StaffMember profile for an existing MEDICAL_STAFF user."""
    user = db.get(User, data.user_id)
    if user is None:
        raise ClinicNotFoundError("User not found")
    if user.role != Role.MEDICAL_STAFF:
        raise ClinicConflictError("User must have MEDICAL_STAFF role")

    services = _resolve_services(db, data.service_ids)
    staff = StaffMember(
        user_id=data.user_id,
        specialty=data.specialty,
        services=services,
    )
    db.add(staff)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ClinicConflictError("Staff profile already exists for this user")
    db.refresh(staff)
    return get_staff(db, staff.id)  # type: ignore[return-value]


def update_staff(
    db: Session, staff: StaffMember, data: StaffMemberUpdate
) -> StaffMember:
    """Update a staff member's specialty, active status, or service assignments."""
    payload = data.model_dump(exclude_unset=True)
    if "service_ids" in payload:
        service_ids = payload.pop("service_ids") or []
        staff.services = _resolve_services(db, service_ids)
    for field, value in payload.items():
        setattr(staff, field, value)
    db.commit()
    return get_staff(db, staff.id)  # type: ignore[return-value]


def list_work_schedules(
    db: Session, staff_member_id: uuid.UUID
) -> list[WorkSchedule]:
    """Return all daily work schedules for a staff member ordered by day."""
    return list(
        db.scalars(
            select(WorkSchedule)
            .where(WorkSchedule.staff_member_id == staff_member_id)
            .order_by(WorkSchedule.day_of_week)
        ).all()
    )


def upsert_work_schedule(
    db: Session, staff_member_id: uuid.UUID, data: WorkScheduleUpsert
) -> WorkSchedule:
    """Create or update a staff member's schedule for a given day_of_week."""
    existing = db.scalar(
        select(WorkSchedule).where(
            WorkSchedule.staff_member_id == staff_member_id,
            WorkSchedule.day_of_week == data.day_of_week,
        )
    )
    if existing is None:
        existing = WorkSchedule(
            staff_member_id=staff_member_id,
            **data.model_dump(),
        )
        db.add(existing)
    else:
        for field, value in data.model_dump().items():
            setattr(existing, field, value)
    db.commit()
    db.refresh(existing)
    return existing


def delete_work_schedule(
    db: Session, staff_member_id: uuid.UUID, day_of_week: int
) -> bool:
    """Delete a staff member's schedule for a day_of_week. Returns True if deleted."""
    existing = db.scalar(
        select(WorkSchedule).where(
            WorkSchedule.staff_member_id == staff_member_id,
            WorkSchedule.day_of_week == day_of_week,
        )
    )
    if existing is None:
        return False
    db.delete(existing)
    db.commit()
    return True
