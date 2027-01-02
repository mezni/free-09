import json
from pathlib import Path

from pydantic import ValidationError

from agent_platform.modules.agents.schemas import AgentManifest


class AgentRegistryRepository:
    """Loads and validates one immutable-by-convention JSON manifest per agent directory."""

    def __init__(self, agents_dir: Path, teams_config_path: Path):
        self.agents_dir = agents_dir
        self.teams_config_path = teams_config_path

    def list(self) -> list[AgentManifest]:
        if not self.agents_dir.exists():
            raise RuntimeError(f"Agents directory not found: {self.agents_dir}")
        manifests: list[AgentManifest] = []
        seen_ids: set[str] = set()
        for manifest_path in sorted(self.agents_dir.glob("*/agent.json")):
            try:
                raw = json.loads(manifest_path.read_text(encoding="utf-8"))
                manifest = AgentManifest.model_validate(raw)
            except (json.JSONDecodeError, ValidationError) as exc:
                raise RuntimeError(f"Invalid agent manifest {manifest_path}: {exc}") from exc
            if manifest.id != manifest_path.parent.name:
                raise RuntimeError(
                    f"Agent id '{manifest.id}' must match directory '{manifest_path.parent.name}'"
                )
            if manifest.id in seen_ids:
                raise RuntimeError(f"Duplicate agent id: {manifest.id}")
            seen_ids.add(manifest.id)
            manifests.append(manifest)
        self._validate_team_references(seen_ids)
        return manifests

    def get(self, agent_id: str) -> AgentManifest | None:
        return next((agent for agent in self.list() if agent.id == agent_id), None)

    def _validate_team_references(self, agent_ids: set[str]) -> None:
        try:
            config = json.loads(self.teams_config_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"Unable to load teams configuration: {exc}") from exc
        unknown = {
            agent_id
            for team_id, team in config.get("teams", {}).items()
            for agent_id in team.get("agents", [])
            if agent_id not in agent_ids
        }
        if unknown:
            raise RuntimeError(f"Teams reference undefined agents: {sorted(unknown)}")
