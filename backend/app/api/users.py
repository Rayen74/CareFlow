"""User management endpoints.

Utility:
    Exposes the current user's profile and lets administrators manage accounts.

Endpoints:
    GET   /users/me         Any authenticated user: their own profile.
    GET   /users            Admin only: paginated list of users.
    POST  /users            Admin only: create a user with any role (this is
                            how receptionists, medical staff and other admins
                            are created).
    PATCH /users/{user_id}  Admin only: update name, role or active status.
                            Admins cannot deactivate or demote themselves, so
                            the system cannot be left without an administrator
                            by accident.
"""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_role
from app.db.session import get_db
from app.models.user import Role, User
from app.schemas.user import UserCreate, UserPage, UserRead, UserUpdate
from app.services import user_service

router = APIRouter(prefix="/users", tags=["users"])

admin_only = require_role(Role.ADMIN)


@router.get("/me", response_model=UserRead)
def me(current: User = Depends(get_current_user)):
    """Return the profile of the authenticated user."""
    return current


@router.get("", response_model=UserPage)
def list_users(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(admin_only),
):
    """List users, paginated (admin only)."""
    items, total = user_service.list_users(db, page, size)
    return UserPage(items=items, total=total, page=page, size=size)


@router.post("", response_model=UserRead, status_code=201)
def create_user(
    data: UserCreate,
    db: Session = Depends(get_db),
    _: User = Depends(admin_only),
):
    """Create a user with an explicit role (admin only)."""
    try:
        return user_service.create_from_admin(db, data)
    except user_service.EmailAlreadyExists:
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")


@router.patch("/{user_id}", response_model=UserRead)
def update_user(
    user_id: uuid.UUID,
    data: UserUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(admin_only),
):
    """Partially update a user (admin only)."""
    user = user_service.get_by_id(db, user_id)
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    if user.id == admin.id and (
        data.is_active is False or (data.role and data.role != Role.ADMIN)
    ):
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "Admins cannot deactivate or demote themselves",
        )
    return user_service.update_user(db, user, data)