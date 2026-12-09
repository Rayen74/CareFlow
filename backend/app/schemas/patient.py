"""Pydantic schemas for administrative patient profiles."""

import uuid
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class PatientUpdate(BaseModel):
    """Payload for updating a patient's administrative profile."""

    phone: str | None = Field(default=None, max_length=30)
    date_of_birth: date | None = None
    notes: str | None = None


class PatientRead(BaseModel):
    """Public representation of an administrative patient profile."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    phone: str | None
    date_of_birth: date | None
    notes: str | None
    created_at: datetime
