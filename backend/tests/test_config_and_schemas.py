"""Tests for UserUpdate null-rejection (Bug 2) and Settings SECRET_KEY validation (Bug 4)."""

import pytest
from pydantic import ValidationError

from app.core.config import EXAMPLE_SECRET_KEY, Settings
from app.models.user import Role
from app.schemas.user import UserUpdate


@pytest.mark.parametrize(
    "payload",
    [
        {"full_name": None},
        {"role": None},
        {"is_active": None},
    ],
)
def test_user_update_rejects_explicit_null(payload: dict):
    """Explicit null on any UserUpdate field must fail validation (422)."""
    with pytest.raises(ValidationError):
        UserUpdate(**payload)


def test_user_update_allows_partial_update():
    """Omitted fields remain None and valid partial updates succeed."""
    update = UserUpdate(full_name="Updated Name")
    assert update.full_name == "Updated Name"
    assert update.role is None
    assert update.is_active is None

    role_update = UserUpdate(role=Role.RECEPTIONIST)
    assert role_update.role == Role.RECEPTIONIST
    assert role_update.full_name is None


def test_settings_rejects_short_secret_key():
    """SECRET_KEY shorter than 32 chars must fail and not leak the key."""
    short_key = "too-short-secret-key"
    with pytest.raises(ValidationError) as exc_info:
        Settings(database_url="sqlite:///:memory:", secret_key=short_key)
    assert short_key not in str(exc_info.value)


def test_settings_rejects_example_secret_key():
    """The example placeholder SECRET_KEY must be rejected and not leaked."""
    with pytest.raises(ValidationError) as exc_info:
        Settings(database_url="sqlite:///:memory:", secret_key=EXAMPLE_SECRET_KEY)
    assert EXAMPLE_SECRET_KEY not in str(exc_info.value)


def test_settings_accepts_valid_secret_key():
    """A 32+ char non-example SECRET_KEY is accepted."""
    valid_key = "a" * 32
    s = Settings(database_url="sqlite:///:memory:", secret_key=valid_key)
    assert s.secret_key == valid_key
