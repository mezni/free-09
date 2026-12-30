from threading import Event, Thread

from agent_platform.application.runtime.worker_runner import (
    ExecutionWorkerRunner,
)


class WorkerLifecycle:
    def __init__(self, runner: ExecutionWorkerRunner) -> None:
        self._runner = runner
        self._stop_event = Event()
        self._thread: Thread | None = None

    def start(self) -> None:
        if self._thread is not None and self._thread.is_alive():
            return

        self._stop_event.clear()
        self._thread = Thread(
            target=self._runner.run_forever,
            args=(self._stop_event,),
            name="agent-platform-execution-worker",
            daemon=False,
        )
        self._thread.start()

    def stop(self, timeout_seconds: float = 10.0) -> None:
        self._stop_event.set()

        if self._thread is not None:
            self._thread.join(timeout=timeout_seconds)

            if self._thread.is_alive():
                raise RuntimeError("Execution worker did not stop in time")

            self._thread = None
