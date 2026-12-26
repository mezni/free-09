from threading import RLock
from typing import Any
from uuid import UUID

from agent_platform.domain.agent import AgentDefinition
from agent_platform.domain.execution import AgentExecution
from agent_platform.execution.engine import AgentExecutionEngine


class ExecutionService:
    def __init__(
        self,
        engine: AgentExecutionEngine,
    ) -> None:
        self.engine = engine
        self._executions: dict[UUID, AgentExecution] = {}
        self._lock = RLock()

    def execute(
        self,
        agent: AgentDefinition,
        input_payload: dict[str, Any],
        requested_by: str,
    ) -> AgentExecution:
        execution = self.engine.execute(
            agent=agent,
            input_payload=input_payload,
            requested_by=requested_by,
        )

        with self._lock:
            self._executions[execution.id] = execution

        return execution

    def get_execution(self, execution_id: UUID) -> AgentExecution:
        with self._lock:
            execution = self._executions.get(execution_id)

        if execution is None:
            raise KeyError(f"Execution '{execution_id}' was not found.")

        return execution
