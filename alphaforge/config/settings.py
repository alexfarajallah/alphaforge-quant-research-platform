"""Application settings for AlphaForge."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings loaded from environment variables."""

    app_name: str = "AlphaForge"
    database_url: str = Field(
        default="sqlite:///artifacts/alphaforge.db",
        description="SQLAlchemy database URL. Docker uses PostgreSQL.",
    )
    artifact_directory: Path = Path("artifacts/runs")
    log_level: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="ALPHAFORGE_",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """Return cached settings."""

    return Settings()
