"""ORM model for application users.

Utility:
    Defines how users are stored in the database (the `users` table).

What it contains:
    - Role: the four roles of the platform (patient, receptionist, medical
      staff, administrator). Permissions are enforced on the backend using
      this value.
    - User: authentication identity with a UUID primary key, unique email,
      Argon2 password hash, role, active flag and creation timestamp.

Note:
    This is the persistence layer only. It stores `hashed_password` and is
    never returned directly to clients; API responses use the Pydantic
    schemas in `app/schemas/user.py`.
"""

import enum
import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class Role(str, enum.Enum):
    """Roles that determine what a user is allowed to do."""

    PATIENT = "PATIENT"
    RECEPTIONIST = "RECEPTIONIST"
    MEDICAL_STAFF = "MEDICAL_STAFF"
    ADMIN = "ADMIN"


class User(Base):
    """A person who can log in to FlowCare."""

    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(150))
    hashed_password: Mapped[str] = mapped_column(String(255))
    role: Mapped[Role] = mapped_column(Enum(Role, name="role"), default=Role.PATIENT)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )