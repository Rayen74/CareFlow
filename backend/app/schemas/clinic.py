"""Pydantic schemas for clinic services, staff members, and work schedules."""

import uuid
from datetime import datetime, time

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ServiceCreate(BaseModel):
    """Payload for creating a clinic service."""

    name: str = Field(min_length=2, max_length=150)
    specialty: str = Field(min_length=2, max_length=100)
    description: str | None = None
    default_duration_minutes: int = Field(ge=5, le=480)


class ServiceUpdate(BaseModel):
    """Payload for partially updating a clinic service."""

    name: str | None = Field(default=None, min_length=2, max_length=150)
    specialty: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = None
    default_duration_minutes: int | None = Field(default=None, ge=5, le=480)
    is_active: bool | None = None


class ServiceRead(BaseModel):
    """Public representation of a clinic service."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    specialty: str
    description: str | None
    default_duration_minutes: int
    is_active: bool
    created_at: datetime


class WorkScheduleUpsert(BaseModel):
    """Payload for creating or updating a staff member's daily schedule."""

    day_of_week: int = Field(ge=0, le=6)
    open_time: time
    close_time: time
    break_start: time | None = None
    break_end: time | None = None

    @model_validator(mode="after")
    def validate_times(self) -> "WorkScheduleUpsert":
        """Ensure open < close and break interval is valid and inside working hours."""
        if self.open_time >= self.close_time:
            raise ValueError("open_time must be before close_time")
        if (self.break_start is None) != (self.break_end is None):
            raise ValueError(
                "break_start and break_end must both be provided or both omitted"
            )
        if self.break_start is not None and self.break_end is not None:
            if self.break_start >= self.break_end:
                raise ValueError("break_start must be before break_end")
            if (
                self.break_start < self.open_time
                or self.break_end > self.close_time
            ):
                raise ValueError(
                    "Break interval must fall within open_time and close_time"
                )
        return self


class WorkScheduleRead(BaseModel):
    """Public representation of a staff member's daily schedule."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    staff_member_id: uuid.UUID
    day_of_week: int
    open_time: time
    close_time: time
    break_start: time | None
    break_end: time | None


class StaffMemberCreate(BaseModel):
    """Payload for creating a staff member profile for a MEDICAL_STAFF user."""

    user_id: uuid.UUID
    specialty: str | None = Field(default=None, max_length=100)
    service_ids: list[uuid.UUID] = Field(default_factory=list)


class StaffMemberUpdate(BaseModel):
    """Payload for updating a staff member profile or service assignments."""

    specialty: str | None = Field(default=None, max_length=100)
    is_active: bool | None = None
    service_ids: list[uuid.UUID] | None = None


class StaffMemberRead(BaseModel):
    """Public representation of a staff member with assigned services."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    specialty: str | None
    is_active: bool
    created_at: datetime
    services: list[ServiceRead] = []
