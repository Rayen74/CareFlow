"""Pydantic schemas for the user API.

Utility:
    Define what clients may send to the API and what the API may return,
    with validation. They are separate from the ORM model on purpose.

Schemas:
    - UserRegister: public sign-up payload. Has no `role`, so a client cannot
      choose their own privileges.
    - UserCreate: administrator-only payload, adds an explicit `role`.
    - UserUpdate: partial update (PATCH); every field is optional.
    - UserRead: public representation of a user. Never includes the password
      or its hash.
    - UserPage: paginated list of users with the total count.
    - Token: response returned after a successful login.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models.user import Role


class UserRegister(BaseModel):
    """Payload for public patient registration."""

    email: EmailStr
    full_name: str = Field(min_length=2, max_length=150)
    password: str = Field(min_length=8, max_length=128)


class UserCreate(UserRegister):
    """Payload for an administrator creating a user with a given role."""

    role: Role


class UserUpdate(BaseModel):
    """Payload for partially updating a user (admin only)."""

    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    role: Role | None = None
    is_active: bool | None = None

    @field_validator("full_name", "role", "is_active", mode="before")
    @classmethod
    def reject_explicit_null(cls, v: object) -> object:
        """Reject explicit null values while still allowing omitted fields."""
        if v is None:
            raise ValueError("Field cannot be null")
        return v


class UserRead(BaseModel):
    """User data safe to return to clients."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    full_name: str
    role: Role
    is_active: bool
    created_at: datetime


class UserPage(BaseModel):
    """One page of users plus pagination metadata."""

    items: list[UserRead]
    total: int
    page: int
    size: int


class Token(BaseModel):
    """OAuth2 bearer token response."""

    access_token: str
    token_type: str = "bearer"