"""Create the first administrator account.

Utility:
    Public registration only creates patients and the admin endpoints require
    an existing admin, so the very first administrator must be created from
    the command line. The script is idempotent: it does nothing if the email
    already exists.

Usage:
    python -m app.scripts.create_admin EMAIL PASSWORD [FULL_NAME]

Example:
    python -m app.scripts.create_admin admin@flowcare.test 'ChangeMe123!'
"""

import sys

from app.db.session import SessionLocal
from app.models.user import Role
from app.services import user_service


def main(email: str, password: str, full_name: str = "Administrator") -> None:
    """Create an ADMIN user unless the email is already registered."""
    with SessionLocal() as db:
        if user_service.get_by_email(db, email):
            print("Admin already exists")
            return
        user_service.create_user(
            db, email=email, full_name=full_name, password=password, role=Role.ADMIN
        )
        print(f"Admin created: {email}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("Usage: python -m app.scripts.create_admin EMAIL PASSWORD [FULL_NAME]")
    main(*sys.argv[1:4])