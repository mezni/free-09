import pytest

from agent_platform.infrastructure.copilot.execution_engine import (
    CopilotExecutionEngine,
)
from agent_platform.infrastructure.runtime.deterministic_engine import (
    DeterministicExecutionEngine,
)
from agent_platform.infrastructure.runtime.engine_factory import (
    create_execution_engine,
)


def test_factory_creates_deterministic_engine():
    engine = create_execution_engine("deterministic")

    assert isinstance(engine, DeterministicExecutionEngine)


def test_factory_creates_copilot_engine():
    engine = create_execution_engine(
        "copilot",
        copilot_runtime_path="/usr/local/bin/copilot",
        copilot_timeout_seconds=90,
    )

    assert isinstance(engine, CopilotExecutionEngine)
    assert engine._timeout_seconds == 90


def test_factory_rejects_unsupported_engine():
    with pytest.raises(ValueError, match="Unsupported execution engine"):
        create_execution_engine("unsupported")  # type: ignore[arg-type]
