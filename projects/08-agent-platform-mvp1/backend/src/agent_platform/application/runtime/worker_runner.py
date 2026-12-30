from threading import Event

from agent_platform.application.runtime.execution_worker import (
    ExecutionWorker,
)


class ExecutionWorkerRunner:
    def __init__(
        self,
        worker: ExecutionWorker,
        poll_interval_seconds: float = 1.0,
    ) -> None:
        if poll_interval_seconds <= 0:
            raise ValueError("poll_interval_seconds must be positive")

        self._worker = worker
        self._poll_interval_seconds = poll_interval_seconds

    def run_once(self) -> bool:
        result = self._worker.process_one(
            timeout_seconds=self._poll_interval_seconds,
        )
        return result is not None

    def run_forever(self, stop_event: Event) -> None:
        while not stop_event.is_set():
            self.run_once()
