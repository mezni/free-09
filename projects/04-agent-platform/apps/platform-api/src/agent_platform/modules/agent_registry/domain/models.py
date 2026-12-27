from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class AgentDefinition:
    name: str
    version: str
    enabled: bool
    entrypoint: str
    capabilities: tuple[str, ...]
    permissions: tuple[str, ...]
    timeout_seconds: int = 15
