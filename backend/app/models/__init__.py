"""ORM models package.

Importing the models here guarantees they are registered on `Base.metadata`,
which Alembic needs in order to detect tables when generating migrations.
"""

from app.models.user import Role, User

__all__ = ["Role", "User"]