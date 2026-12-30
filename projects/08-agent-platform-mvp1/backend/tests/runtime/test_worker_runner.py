from threading import Event

import pytest

from agent_platform.application.runtime.worker_runner import (
    ExecutionWorkerRunner,
)


class FakeWorker:
    def __init__(self, results=None):
        self.results = list(results or [])
        self.calls = 0

    def process_one(self, timeout_seconds=1.0):
        self.calls += 1

        if self.results:
            return self.results.pop(0)

        return None


def test_runner_processes_one_message() -> None:
    worker = FakeWorker(results=[object()])

    runner = ExecutionWorkerRunner(
        worker=worker,
        poll_interval_seconds=0.01,
    )

    assert runner.run_once() is True
    assert worker.calls == 1


def test_runner_returns_false_when_queue_is_empty() -> None:
    worker = FakeWorker()

    runner = ExecutionWorkerRunner(
        worker=worker,
        poll_interval_seconds=0.01,
    )

    assert runner.run_once() is False


def test_runner_rejects_invalid_poll_interval() -> None:
    with pytest.raises(ValueError, match="positive"):
        ExecutionWorkerRunner(
            worker=FakeWorker(),
            poll_interval_seconds=0,
        )


def test_runner_stops_when_stop_event_is_set() -> None:
    worker = FakeWorker()
    stop_event = Event()
    stop_event.set()

    runner = ExecutionWorkerRunner(
        worker=worker,
        poll_interval_seconds=0.01,
    )

    runner.run_forever(stop_event)

    assert worker.calls == 0
