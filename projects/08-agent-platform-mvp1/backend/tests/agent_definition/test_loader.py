from pathlib import Path

import pytest

from agent_platform.agent_definition import (
    AgentDefinitionLoadError,
    AgentDefinitionValidationError,
    load_agent_definition,
)

EXAMPLE_PATH = (
    Path(__file__).parents[3]
    / "environments"
    / "examples"
    / "agents"
    / "code-review"
    / "agent.yaml"
)


def test_load_example_agent_definition() -> None:
    definition = load_agent_definition(EXAMPLE_PATH)

    assert definition.name == "Code Review Agent"
    assert definition.slug == "code-review"
    assert definition.version == "1.0.0"
    assert len(definition.tools) == 2


def test_missing_definition_file() -> None:
    with pytest.raises(AgentDefinitionLoadError):
        load_agent_definition("missing-agent.yaml")


def test_invalid_yaml_file(tmp_path: Path) -> None:
    path = tmp_path / "agent.yaml"
    path.write_text("name: [invalid", encoding="utf-8")

    with pytest.raises(AgentDefinitionLoadError):
        load_agent_definition(path)


def test_invalid_definition(tmp_path: Path) -> None:
    path = tmp_path / "agent.yaml"
    path.write_text(
        """
name: Invalid Agent
slug: INVALID
description: Invalid
version: "1.0.0"
owner_team: application-engineering
capabilities:
  - unknown_capability
""",
        encoding="utf-8",
    )

    with pytest.raises(AgentDefinitionValidationError):
        load_agent_definition(path)
