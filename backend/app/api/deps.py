"""Shared FastAPI dependencies for authentication and authorization.

Utility:
    Enforces access control on the backend, so permissions never depend on
    the frontend hiding buttons.

What it provides:
    - get_current_user: reads the Bearer token, validates it, loads the user
      and rejects missing/invalid tokens, unknown users and deactivated
      accounts with 401. Deactivating a user therefore invalidates their
      existing tokens immediately.
    - require_role(*roles): dependency factory that returns 403 unless the
      current user has one of the given roles.

Example:
    @router.get("/reports", dependencies=[Depends(require_role(Role.ADMIN))])
"""

import uuid

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.user import Role, User
from app.services import user_service

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> User:
    """Return the authenticated, active user or raise 401."""
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    sub = decode_access_token(token)
    if sub is None:
        raise credentials_error
    try:
        user_id = uuid.UUID(sub)
    except ValueError:
        raise credentials_error
    user = user_service.get_by_id(db, user_id)
    if user is None or not user.is_active:
        raise credentials_error
    return user


def require_role(*roles: Role):
    """Build a dependency that only lets users with one of `roles` through."""

    def checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return user

    return checker