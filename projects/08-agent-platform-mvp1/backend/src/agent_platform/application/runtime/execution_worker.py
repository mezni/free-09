from agent_platform.application.runtime.execution_queue import (
    ExecutionQueue,
)
from agent_platform.application.runtime.execution_runtime import (
    ExecutionRuntimeService,
)
from agent_platform.application.runtime.worker_result import WorkerResult


class ExecutionWorker:
    def __init__(
        self,
        queue: ExecutionQueue,
        runtime: ExecutionRuntimeService,
    ) -> None:
        self._queue = queue
        self._runtime = runtime

    def process_one(
        self,
        timeout_seconds: float = 1.0,
    ) -> WorkerResult | None:
        delivery = self._queue.receive(
            timeout_seconds=timeout_seconds,
        )

        if delivery is None:
            return None

        message = delivery.message

        try:
            runtime_result = self._runtime.run(
                execution_id=message.execution_id,
                tenant_id=message.tenant_id,
            )
        except Exception as exc:  # noqa: BLE001
            # Worker failures: reject for retry or dead-letter.
            self._queue.reject(
                receipt_id=delivery.receipt_id,
                requeue=True,
            )

            return WorkerResult(
                execution_id=message.execution_id,
                processed=False,
                error=str(exc),
            )

        # A FAILED RuntimeResult means the runtime successfully recorded
        # the execution failure. It is therefore safe to acknowledge.
        self._queue.acknowledge(
            receipt_id=delivery.receipt_id,
        )

        return WorkerResult(
            execution_id=message.execution_id,
            processed=True,
            runtime_result=runtime_result,
        )
