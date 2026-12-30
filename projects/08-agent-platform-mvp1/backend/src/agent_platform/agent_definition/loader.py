from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from agent_platform.agent_definition.exceptions import (
    AgentDefinitionLoadError,
    AgentDefinitionValidationError,
)
from agent_platform.agent_definition.models import AgentDefinition


def load_agent_definition(path: str | Path) -> AgentDefinition:
    definition_path = Path(path)

    try:
        raw_content = definition_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise AgentDefinitionLoadError(
            f"Cannot read agent definition: {definition_path}"
        ) from exc

    try:
        data: Any = yaml.safe_load(raw_content)
    except yaml.YAMLError as exc:
        raise AgentDefinitionLoadError(
            f"Invalid YAML in agent definition: {definition_path}"
        ) from exc

    if not isinstance(data, dict):
        raise AgentDefinitionLoadError("Agent definition must contain a YAML mapping.")

    try:
        return AgentDefinition.model_validate(data)
    except ValidationError as exc:
        raise AgentDefinitionValidationError(
            f"Agent definition validation failed: {exc}"
        ) from exc
