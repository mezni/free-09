from agent_platform.application.runtime.execution_context import (
    ExecutionContext,
)
from agent_platform.application.runtime.execution_engine import (
    ExecutionEngine,
)
from agent_platform.application.runtime.runtime_result import RuntimeResult
from agent_platform.domain.enums import ExecutionStatus
from agent_platform.domain.repositories.execution_repository import (
    ExecutionRepository,
)


class ExecutionRuntimeService:
    def __init__(
        self,
        execution_repository: ExecutionRepository,
        engine: ExecutionEngine,
    ) -> None:
        self._execution_repository = execution_repository
        self._engine = engine

    def run(
        self,
        execution_id,
        tenant_id,
    ) -> RuntimeResult:
        execution = self._execution_repository.get_by_id(
            tenant_id=tenant_id,
            execution_id=execution_id,
        )

        if execution is None:
            raise ValueError("Execution not found")

        if execution.status != ExecutionStatus.QUEUED:
            raise ValueError(
                f"Execution cannot start from status: {execution.status.value}"
            )

        execution.start()
        self._execution_repository.update(execution)

        context = ExecutionContext(
            execution_id=execution.id,
            tenant_id=execution.tenant_id,
            team_id=execution.team_id,
            agent_id=execution.agent_id,
            agent_version_id=execution.agent_version_id,
            requested_by=execution.requested_by,
            task=execution.task,
        )

        try:
            engine_result = self._engine.execute(context)
        except Exception as exc:  # noqa: BLE001
            # Engine failures must transition the execution to FAILED.
            execution.fail(str(exc))
            self._execution_repository.update(execution)

            return RuntimeResult(
                execution_id=execution.id,
                status=execution.status,
                failure_reason=execution.failure_reason,
            )

        execution.succeed(engine_result.output)
        self._execution_repository.update(execution)

        return RuntimeResult(
            execution_id=execution.id,
            status=execution.status,
            output=engine_result.output,
        )
