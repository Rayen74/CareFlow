"""Authentication endpoints.

Utility:
    Lets people create a patient account and obtain an access token.

Endpoints:
    POST /auth/register  Public sign-up. The role is always PATIENT, whatever
                         the client sends. Returns 409 if the email exists.
    POST /auth/login     OAuth2 password form (`username` = email, `password`).
                         Returns a JWT bearer token, or 401 with a generic
                         message that does not reveal whether the email exists.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.security import create_access_token
from app.db.session import get_db
from app.models.user import Role
from app.schemas.user import Token, UserRead, UserRegister
from app.services import user_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=201)
def register(data: UserRegister, db: Session = Depends(get_db)):
    """Public registration: always creates a PATIENT account."""
    try:
        return user_service.create_user(
            db,
            email=data.email,
            full_name=data.full_name,
            password=data.password,
            role=Role.PATIENT,
        )
    except user_service.EmailAlreadyExists:
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")


@router.post("/login", response_model=Token)
def login(
    form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)
):
    """Exchange email and password for a JWT access token."""
    user = user_service.authenticate(db, form.username, form.password)
    if user is None:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return Token(access_token=create_access_token(str(user.id)))