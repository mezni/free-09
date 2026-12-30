from dataclasses import dataclass
from typing import Protocol

from agent_platform.application.runtime.execution_context import (
    ExecutionContext,
)


@dataclass(frozen=True, slots=True)
class EngineResult:
    output: str


class ExecutionEngine(Protocol):
    def execute(self, context: ExecutionContext) -> EngineResult:
        """
        Execute an agent task.

        Implementations may raise an exception when execution fails.
        """
        ...
