"""ORM model for clinic appointments."""

import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.clinic import Service, StaffMember
from app.models.patient import Patient


class AppointmentStatus(str, enum.Enum):
    """Lifecycle status of an appointment."""

    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"


class Appointment(Base):
    """Scheduled appointment linking a patient, staff member, and service."""

    __tablename__ = "appointments"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    patient_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("patients.id", ondelete="CASCADE"), index=True
    )
    staff_member_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("staff_members.id", ondelete="CASCADE"), index=True
    )
    service_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("services.id", ondelete="RESTRICT"), index=True
    )
    start_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), index=True
    )
    end_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), index=True
    )
    status: Mapped[AppointmentStatus] = mapped_column(
        Enum(AppointmentStatus, name="appointment_status"),
        default=AppointmentStatus.CONFIRMED,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    patient: Mapped[Patient] = relationship()
    staff_member: Mapped[StaffMember] = relationship()
    service: Mapped[Service] = relationship()
