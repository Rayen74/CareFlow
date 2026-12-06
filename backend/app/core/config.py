"""Application settings loaded from environment variables.

Utility:
    Centralizes configuration so no secret or connection string is hardcoded.
    Values come from real environment variables first, then from the local
    `.env` file (development only).

Required variables:
    DATABASE_URL  SQLAlchemy connection string for PostgreSQL.
    SECRET_KEY    Secret used to sign JWT tokens. Must be long and random.

Optional variables:
    ALGORITHM                    JWT signing algorithm (default HS256).
    ACCESS_TOKEN_EXPIRE_MINUTES  Token lifetime in minutes (default 30).

The application fails at startup if a required variable is missing, which is
intentional: it prevents running with an insecure default.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed container for all application settings."""

    database_url: str
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()