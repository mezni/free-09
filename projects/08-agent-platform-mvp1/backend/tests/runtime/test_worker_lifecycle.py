from threading import Event
from time import sleep

from agent_platform.application.runtime.worker_lifecycle import (
    WorkerLifecycle,
)


class BlockingRunner:
    def __init__(self) -> None:
        self.started = Event()
        self.stopped = Event()

    def run_forever(self, stop_event: Event) -> None:
        self.started.set()

        while not stop_event.is_set():
            sleep(0.01)

        self.stopped.set()


def test_lifecycle_starts_and_stops_worker() -> None:
    runner = BlockingRunner()
    lifecycle = WorkerLifecycle(runner=runner)

    lifecycle.start()

    assert runner.started.wait(timeout=1.0)

    lifecycle.stop(timeout_seconds=1.0)

    assert runner.stopped.is_set()


def test_lifecycle_start_is_idempotent() -> None:
    runner = BlockingRunner()
    lifecycle = WorkerLifecycle(runner=runner)

    lifecycle.start()
    lifecycle.start()

    assert runner.started.wait(timeout=1.0)

    lifecycle.stop(timeout_seconds=1.0)
