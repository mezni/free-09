from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Agent Platform API"
    app_version: str = "0.1.0"
    environment: str = "development"

    database_url: str = Field(
        default="postgresql+psycopg://agent_platform:local-dev-only@localhost:5434/agent_platform",
        validation_alias="PLATFORM_DATABASE_URL",
    )

    cors_origins: list[str] = Field(
        default=["http://localhost:5173"],
        validation_alias="PLATFORM_CORS_ORIGINS",
    )

    identity_dir: Path = Field(
        default=(
            Path(__file__).resolve().parents[3]
            / "environments/clients/insurance-demo/identity"
        ),
        validation_alias="PLATFORM_IDENTITY_DIR",
    )

    mcp_demo_subject: str = Field(
        default="local|alice",
        validation_alias="PLATFORM_MCP_DEMO_SUBJECT",
    )

    execution_engine: Literal["deterministic", "copilot"] = Field(
        default="deterministic",
        validation_alias="PLATFORM_EXECUTION_ENGINE",
    )

    copilot_runtime_path: str | None = Field(
        default=None,
        validation_alias="PLATFORM_COPILOT_RUNTIME_PATH",
    )

    copilot_timeout_seconds: float = Field(
        default=120.0,
        gt=0,
        validation_alias="PLATFORM_COPILOT_TIMEOUT_SECONDS",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
