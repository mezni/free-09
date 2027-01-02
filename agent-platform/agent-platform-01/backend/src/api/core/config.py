from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    app_name: str = "Agent Platform"
    app_env: str = "local"
    api_host: str = "127.0.0.1"
    api_port: int = 8000

    database_url: str = f"sqlite+aiosqlite:///{BACKEND_DIR / 'agent_platform.db'}"

    github_token: str | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()
