from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

REPOSITORY_ROOT = Path(__file__).resolve().parents[4]


class Settings(BaseSettings):
    app_name: str = "Agent Platform API"
    api_prefix: str = "/api/v1"
    teams_config_path: Path = REPOSITORY_ROOT / "config" / "teams.json"
    agents_dir: Path = REPOSITORY_ROOT / "agents"
    knowledge_dir: Path = REPOSITORY_ROOT / "knowledge"
    model_config = SettingsConfigDict(env_prefix="AGENT_PLATFORM_", env_file=".env", extra="ignore")


settings = Settings()
