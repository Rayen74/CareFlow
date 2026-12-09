"""API endpoints for clinic services, staff members, and work schedules."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_role
from app.db.session import get_db
from app.models.user import Role, User
from app.schemas.clinic import (
    ServiceCreate,
    ServiceRead,
    ServiceUpdate,
    StaffMemberCreate,
    StaffMemberRead,
    StaffMemberUpdate,
    WorkScheduleRead,
    WorkScheduleUpsert,
)
from app.services import clinic_service

router = APIRouter(tags=["clinic"])

admin_or_receptionist = require_role(Role.ADMIN, Role.RECEPTIONIST)


@router.get("/services", response_model=list[ServiceRead])
def list_services(
    active_only: bool = Query(True),
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    """List clinic services. Patients always see active services only."""
    effective_active_only = (
        True if current.role == Role.PATIENT else active_only
    )
    return clinic_service.list_services(db, active_only=effective_active_only)


@router.post(
    "/services",
    response_model=ServiceRead,
    status_code=status.HTTP_201_CREATED,
)
def create_service(
    data: ServiceCreate,
    db: Session = Depends(get_db),
    _: User = Depends(admin_or_receptionist),
):
    """Create a new clinic service (ADMIN/RECEPTIONIST)."""
    try:
        return clinic_service.create_service(db, data)
    except clinic_service.ClinicConflictError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc))


@router.patch("/services/{service_id}", response_model=ServiceRead)
def update_service(
    service_id: uuid.UUID,
    data: ServiceUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(admin_or_receptionist),
):
    """Update or deactivate a clinic service (ADMIN/RECEPTIONIST)."""
    service = clinic_service.get_service(db, service_id)
    if service is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Service not found")
    try:
        return clinic_service.update_service(db, service, data)
    except clinic_service.ClinicConflictError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc))


@router.get("/staff", response_model=list[StaffMemberRead])
def list_staff(
    active_only: bool = Query(True),
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    """List staff members. Patients see active staff only."""
    effective_active_only = (
        True if current.role == Role.PATIENT else active_only
    )
    return clinic_service.list_staff(db, active_only=effective_active_only)


@router.post(
    "/staff",
    response_model=StaffMemberRead,
    status_code=status.HTTP_201_CREATED,
)
def create_staff(
    data: StaffMemberCreate,
    db: Session = Depends(get_db),
    _: User = Depends(admin_or_receptionist),
):
    """Create a staff member profile for a MEDICAL_STAFF user."""
    try:
        return clinic_service.create_staff(db, data)
    except clinic_service.ClinicNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    except clinic_service.ClinicConflictError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc))


@router.patch("/staff/{staff_id}", response_model=StaffMemberRead)
def update_staff(
    staff_id: uuid.UUID,
    data: StaffMemberUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(admin_or_receptionist),
):
    """Update a staff member profile or assigned services."""
    staff = clinic_service.get_staff(db, staff_id)
    if staff is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Staff member not found")
    try:
        return clinic_service.update_staff(db, staff, data)
    except clinic_service.ClinicNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))


@router.get("/staff/me/schedules", response_model=list[WorkScheduleRead])
def get_my_schedules(
    db: Session = Depends(get_db),
    current: User = Depends(require_role(Role.MEDICAL_STAFF)),
):
    """Return the authenticated medical staff member's own schedules."""
    staff = clinic_service.get_staff_by_user_id(db, current.id)
    if staff is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Staff profile not found")
    return clinic_service.list_work_schedules(db, staff.id)


@router.get(
    "/staff/{staff_id}/schedules", response_model=list[WorkScheduleRead]
)
def get_staff_schedules(
    staff_id: uuid.UUID,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    """Return schedules for a staff member (ADMIN/RECEPTIONIST or own MEDICAL_STAFF)."""
    staff = clinic_service.get_staff(db, staff_id)
    if staff is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Staff member not found")
    if current.role == Role.MEDICAL_STAFF:
        if staff.user_id != current.id:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN, "Insufficient permissions"
            )
    elif current.role not in (Role.ADMIN, Role.RECEPTIONIST):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, "Insufficient permissions"
        )
    return clinic_service.list_work_schedules(db, staff_id)


@router.put("/staff/{staff_id}/schedules", response_model=WorkScheduleRead)
def upsert_staff_schedule(
    staff_id: uuid.UUID,
    data: WorkScheduleUpsert,
    db: Session = Depends(get_db),
    _: User = Depends(admin_or_receptionist),
):
    """Create or update a daily work schedule for a staff member."""
    staff = clinic_service.get_staff(db, staff_id)
    if staff is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Staff member not found")
    return clinic_service.upsert_work_schedule(db, staff_id, data)


@router.delete(
    "/staff/{staff_id}/schedules/{day_of_week}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_staff_schedule(
    staff_id: uuid.UUID,
    day_of_week: int,
    db: Session = Depends(get_db),
    _: User = Depends(admin_or_receptionist),
):
    """Delete a daily work schedule for a staff member."""
    deleted = clinic_service.delete_work_schedule(db, staff_id, day_of_week)
    if not deleted:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Schedule not found")
