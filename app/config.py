from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_DATABASE_URL = (
    "postgresql+psycopg2://postgres:root@localhost:5432/booking_test"
)
DEFAULT_SECRET_KEY = "I-want-to-get-a-job-in-it-plz123"
DEFAULT_ALGORITHM = "HS256"
DEFAULT_ACCESS_TOKEN_EXPIRE_MINUTES = 30


class Settings(BaseSettings):
    DATABASE_URL: str = Field(
        default=DEFAULT_DATABASE_URL,
        description="Database connection URL.",
    )
    SECRET_KEY: str = Field(
        default=DEFAULT_SECRET_KEY,
        min_length=32,
        description="JWT secret key with at least 32 characters.",
    )
    ALGORITHM: str = Field(
        default=DEFAULT_ALGORITHM,
        description="JWT signing algorithm.",
    )
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=DEFAULT_ACCESS_TOKEN_EXPIRE_MINUTES,
        ge=1,
        description="JWT access token lifetime in minutes.",
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )


settings = Settings()

