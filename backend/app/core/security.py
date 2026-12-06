"""Password hashing and JWT access-token helpers.

Utility:
    Keeps all cryptographic operations in one place so the rest of the code
    never handles raw hashing or token logic directly.

What it does:
    - hash_password / verify_password: Argon2 hashing via pwdlib. Plain
      passwords are never stored or logged.
    - create_access_token: builds a signed, expiring JWT whose subject (`sub`)
      is the user's UUID.
    - decode_access_token: validates signature and expiry, returning the
      subject or None if the token is invalid.
    - DUMMY_HASH: a precomputed hash used to spend the same time verifying
      unknown emails as known ones, which prevents user enumeration through
      response timing.
"""

from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from app.core.config import settings

password_hash = PasswordHash.recommended()

# Verified against when the email does not exist, to equalize response time.
DUMMY_HASH = password_hash.hash("dummy-password-for-timing")


def hash_password(password: str) -> str:
    """Return the Argon2 hash of a plain-text password."""
    return password_hash.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    """Check a plain-text password against a stored hash."""
    return password_hash.verify(plain, hashed)


def create_access_token(subject: str) -> str:
    """Create a signed JWT for `subject` (the user id) that expires automatically."""
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.access_token_expire_minutes
    )
    return jwt.encode(
        {"sub": subject, "exp": expire},
        settings.secret_key,
        algorithm=settings.algorithm,
    )


def decode_access_token(token: str) -> str | None:
    """Return the token subject if the token is valid and not expired, else None."""
    try:
        payload = jwt.decode(
            token, settings.secret_key, algorithms=[settings.algorithm]
        )
    except jwt.InvalidTokenError:
        return None
    return payload.get("sub")