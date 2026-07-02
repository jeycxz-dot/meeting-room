from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str = Field(
        ...,
        description="Database connection URL.",
    )
    SECRET_KEY: str = Field(
        ...,
        min_length=32,
        description="JWT secret key with at least 32 characters.",
    )
    ALGORITHM: str = Field(
        ...,
        description="JWT signing algorithm.",
    )
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        ...,
        ge=1,
        description="JWT access token lifetime in minutes.",
    )
    POSTGRES_USER: str | None = Field(
        default=None,
        description="PostgreSQL user for Docker Compose.",
    )
    POSTGRES_PASSWORD: str | None = Field(
        default=None,
        description="PostgreSQL password for Docker Compose.",
    )
    POSTGRES_DB: str | None = Field(
        default=None,
        description="PostgreSQL database name for Docker Compose.",
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )


settings = Settings()
