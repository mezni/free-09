from agent_platform.application.runtime.execution_context import (
    ExecutionContext,
)
from agent_platform.application.runtime.execution_engine import (
    EngineResult,
)


class DeterministicExecutionEngine:
    """
    Local engine used to validate runtime orchestration.

    This is not an AI engine and does not invoke Copilot SDK.
    """

    def execute(self, context: ExecutionContext) -> EngineResult:
        return EngineResult(
            output=(
                "Execution completed successfully. "
                f"Agent: {context.agent_id}. "
                f"Version: {context.agent_version_id}."
            )
        )
