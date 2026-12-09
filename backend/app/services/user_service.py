"""User business logic and database operations.

Utility:
    Holds everything about users that is not HTTP-specific, so routes stay
    thin and the logic is easy to unit test.

What it does:
    - get_by_email / get_by_id: lookups (emails are stored in lowercase).
    - create_user / create_from_admin: create an account with a hashed
      password; raise EmailAlreadyExists on duplicates, relying on the database
      unique constraint so concurrent registrations are safe.
    - authenticate: verify credentials; returns None for unknown email, wrong
      password or deactivated account, in constant-ish time.
    - list_users: paginated listing with a stable order.
    - update_user: apply a partial update.
"""

import uuid

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import DUMMY_HASH, hash_password, verify_password
from app.models.patient import Patient
from app.models.user import Role, User
from app.schemas.user import UserCreate, UserUpdate


class EmailAlreadyExists(Exception):
    """Raised when creating a user whose email is already registered."""


def get_by_email(db: Session, email: str) -> User | None:
    """Return the user with this email (case-insensitive) or None."""
    return db.scalar(select(User).where(User.email == email.lower()))


def get_by_id(db: Session, user_id: uuid.UUID) -> User | None:
    """Return the user with this UUID or None."""
    return db.get(User, user_id)


def create_user(
    db: Session, *, email: str, full_name: str, password: str, role: Role
) -> User:
    """Create and persist a user, hashing the password.

    Raises:
        EmailAlreadyExists: if the email is already used.
    """
    user = User(
        email=email.lower(),
        full_name=full_name,
        hashed_password=hash_password(password),
        role=role,
    )
    db.add(user)
    try:
        db.flush()
        if role == Role.PATIENT:
            db.add(Patient(user_id=user.id))
        db.commit()
    except IntegrityError:
        db.rollback()
        raise EmailAlreadyExists()
    db.refresh(user)
    return user


def create_from_admin(db: Session, data: UserCreate) -> User:
    """Create a user with the role chosen by an administrator."""
    return create_user(
        db,
        email=data.email,
        full_name=data.full_name,
        password=data.password,
        role=data.role,
    )


def authenticate(db: Session, email: str, password: str) -> User | None:
    """Return the user if credentials are valid and the account is active."""
    user = get_by_email(db, email)
    if user is None:
        verify_password(password, DUMMY_HASH)  # equalize timing
        return None
    if not verify_password(password, user.hashed_password):
        return None
    if not user.is_active:
        return None
    return user


def list_users(db: Session, page: int, size: int) -> tuple[list[User], int]:
    """Return one page of users and the total number of users."""
    total = db.scalar(select(func.count()).select_from(User)) or 0
    items = db.scalars(
        select(User)
        .order_by(User.created_at, User.id)
        .offset((page - 1) * size)
        .limit(size)
    ).all()
    return list(items), total


def update_user(db: Session, user: User, data: UserUpdate) -> User:
    """Apply only the fields explicitly provided in `data` and save."""
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return user