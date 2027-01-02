import json
from pathlib import Path

from agent_platform.modules.teams.schemas import TeamsConfig


class TeamsConfigRepository:
    """Read-only repository for the file-backed MVP team directory."""

    def __init__(self, config_path: Path):
        self.config_path = config_path

    def load(self) -> TeamsConfig:
        try:
            raw = json.loads(self.config_path.read_text(encoding="utf-8"))
        except FileNotFoundError as exc:
            raise RuntimeError(f"Teams configuration not found: {self.config_path}") from exc
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"Invalid JSON in teams configuration: {exc}") from exc
        config = TeamsConfig.model_validate(raw)
        unknown_teams = {user.team for user in config.users.values()} - set(config.teams)
        if unknown_teams:
            raise RuntimeError(f"Users reference undefined teams: {sorted(unknown_teams)}")
        return config
