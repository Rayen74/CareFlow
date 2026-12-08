"""Application settings loaded from environment variables.

Utility:
    Centralizes configuration so no secret or connection string is hardcoded.
    Values come from real environment variables first, then from the local
    `.env` file (development only).

Required variables:
    DATABASE_URL  SQLAlchemy connection string for PostgreSQL.
    SECRET_KEY    Secret used to sign JWT tokens. Must be at least 32 characters
                  and not the example placeholder.

Optional variables:
    ALGORITHM                    JWT signing algorithm (default HS256).
    ACCESS_TOKEN_EXPIRE_MINUTES  Token lifetime in minutes (default 30).

The application fails at startup if a required variable is missing or weak,
which is intentional: it prevents running with an insecure default.
"""

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

EXAMPLE_SECRET_KEY = "change-me-with-openssl-rand-hex-32"
MIN_SECRET_KEY_LENGTH = 32


class Settings(BaseSettings):
    """Typed container for all application settings."""

    database_url: str
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    model_config = SettingsConfigDict(
        env_file=".env",
        hide_input_in_errors=True,
    )

    @field_validator("secret_key")
    @classmethod
    def validate_secret_key(cls, v: str) -> str:
        """Ensure SECRET_KEY is at least 32 chars and not the example placeholder."""
        if len(v) < MIN_SECRET_KEY_LENGTH:
            raise ValueError(
                f"SECRET_KEY must be at least {MIN_SECRET_KEY_LENGTH} characters long"
            )
        if v == EXAMPLE_SECRET_KEY:
            raise ValueError(
                "SECRET_KEY must not use the example placeholder value"
            )
        return v


settings = Settings()
