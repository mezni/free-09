from typing import Literal

from agent_platform.application.runtime.execution_engine import (
    ExecutionEngine,
)
from agent_platform.infrastructure.copilot.client_factory import (
    CopilotClientFactory,
)
from agent_platform.infrastructure.copilot.execution_engine import (
    CopilotExecutionEngine,
)
from agent_platform.infrastructure.runtime.deterministic_engine import (
    DeterministicExecutionEngine,
)

ExecutionEngineType = Literal["deterministic", "copilot"]


def create_execution_engine(
    engine_type: ExecutionEngineType,
    *,
    copilot_runtime_path: str | None = None,
    copilot_timeout_seconds: float = 120.0,
) -> ExecutionEngine:
    if engine_type == "deterministic":
        return DeterministicExecutionEngine()

    if engine_type == "copilot":
        return CopilotExecutionEngine(
            client_factory=CopilotClientFactory(
                runtime_path=copilot_runtime_path,
            ),
            timeout_seconds=copilot_timeout_seconds,
        )

    raise ValueError(f"Unsupported execution engine: {engine_type}")
