from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "agent-platform-control-plane"
    app_env: Literal["local", "test", "staging", "production"] = "local"
    log_level: str = "INFO"
    host: str = "127.0.0.1"
    port: int = Field(default=8000, ge=1, le=65535)
    database_url: str = (
        "postgresql+psycopg://agent_platform_app:local-app-password@localhost:5432/agent_platform"
    )
    database_migration_url: str = "postgresql+psycopg://agent_platform_owner:local-owner-password@localhost:5432/agent_platform"


@lru_cache
def get_settings() -> Settings:
    return Settings()
