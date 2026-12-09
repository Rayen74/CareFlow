"""Pydantic schemas for clinic appointments."""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, field_validator

from app.models.appointment import AppointmentStatus


def _ensure_timezone_aware(dt: datetime) -> datetime:
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError("Datetime must be timezone-aware")
    return dt


class AppointmentCreate(BaseModel):
    """Payload for booking an appointment. End time is computed server-side."""

    patient_id: uuid.UUID | None = None
    staff_member_id: uuid.UUID
    service_id: uuid.UUID
    start_at: datetime

    @field_validator("start_at")
    @classmethod
    def validate_start_at_tz(cls, v: datetime) -> datetime:
        """Require timezone-aware start_at."""
        return _ensure_timezone_aware(v)


class AppointmentReschedule(BaseModel):
    """Payload for rescheduling an existing appointment."""

    start_at: datetime

    @field_validator("start_at")
    @classmethod
    def validate_start_at_tz(cls, v: datetime) -> datetime:
        """Require timezone-aware start_at."""
        return _ensure_timezone_aware(v)


class AppointmentRead(BaseModel):
    """Public representation of a clinic appointment."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    patient_id: uuid.UUID
    staff_member_id: uuid.UUID
    service_id: uuid.UUID
    start_at: datetime
    end_at: datetime
    status: AppointmentStatus
    created_at: datetime
