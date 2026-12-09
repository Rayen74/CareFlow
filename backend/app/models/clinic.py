"""ORM models for clinic services, staff members, and work schedules."""

import uuid
from datetime import datetime, time

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Table,
    Text,
    Time,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.user import User

staff_services = Table(
    "staff_services",
    Base.metadata,
    Column(
        "staff_member_id",
        Uuid,
        ForeignKey("staff_members.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "service_id",
        Uuid,
        ForeignKey("services.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


class Service(Base):
    """A clinic service/specialty with a default appointment duration."""

    __tablename__ = "services"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(150), unique=True, index=True)
    specialty: Mapped[str] = mapped_column(String(100), index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    default_duration_minutes: Mapped[int] = mapped_column(Integer)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    staff_members: Mapped[list["StaffMember"]] = relationship(
        secondary=staff_services, back_populates="services"
    )


class StaffMember(Base):
    """Medical staff profile linked 1-to-1 with a MEDICAL_STAFF user."""

    __tablename__ = "staff_members"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True
    )
    specialty: Mapped[str | None] = mapped_column(String(100), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    user: Mapped[User] = relationship()
    services: Mapped[list[Service]] = relationship(
        secondary=staff_services, back_populates="staff_members"
    )
    work_schedules: Mapped[list["WorkSchedule"]] = relationship(
        back_populates="staff_member", cascade="all, delete-orphan"
    )


class WorkSchedule(Base):
    """Daily working hours and optional break window for a staff member."""

    __tablename__ = "work_schedules"
    __table_args__ = (
        UniqueConstraint(
            "staff_member_id", "day_of_week", name="uq_staff_day"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    staff_member_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("staff_members.id", ondelete="CASCADE"),
        index=True,
    )
    day_of_week: Mapped[int] = mapped_column(Integer)
    open_time: Mapped[time] = mapped_column(Time)
    close_time: Mapped[time] = mapped_column(Time)
    break_start: Mapped[time | None] = mapped_column(Time, nullable=True)
    break_end: Mapped[time | None] = mapped_column(Time, nullable=True)

    staff_member: Mapped[StaffMember] = relationship(
        back_populates="work_schedules"
    )
