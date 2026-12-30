from queue import Empty, Queue
from threading import RLock
from uuid import UUID, uuid4

from agent_platform.application.runtime.execution_queue import (
    ExecutionDelivery,
    ExecutionMessage,
)


class InMemoryExecutionQueue:
    """
    Thread-safe local execution queue.

    Supports:
    - Publishing messages
    - Receiving messages
    - Acknowledging successful processing
    - Rejecting and optionally requeuing messages
    - Dead-letter storage for rejected messages
    """

    def __init__(self) -> None:
        self._queue: Queue[ExecutionMessage] = Queue()
        self._in_flight: dict[UUID, ExecutionMessage] = {}
        self._dead_letters: list[ExecutionMessage] = []
        self._lock = RLock()

    def publish(self, message: ExecutionMessage) -> None:
        self._queue.put(message)

    def receive(
        self,
        timeout_seconds: float = 1.0,
    ) -> ExecutionDelivery | None:
        if timeout_seconds < 0:
            raise ValueError("timeout_seconds cannot be negative")

        try:
            message = self._queue.get(
                block=True,
                timeout=timeout_seconds,
            )
        except Empty:
            return None

        receipt_id = uuid4()

        with self._lock:
            self._in_flight[receipt_id] = message

        return ExecutionDelivery(
            receipt_id=receipt_id,
            message=message,
        )

    def acknowledge(self, receipt_id: UUID) -> None:
        with self._lock:
            if receipt_id not in self._in_flight:
                raise ValueError("Unknown or already completed receipt")

            del self._in_flight[receipt_id]

    def reject(
        self,
        receipt_id: UUID,
        requeue: bool = True,
    ) -> None:
        with self._lock:
            message = self._in_flight.pop(receipt_id, None)

            if message is None:
                raise ValueError("Unknown or already completed receipt")

            if requeue:
                self._queue.put(message)
            else:
                self._dead_letters.append(message)

    @property
    def dead_letters(self) -> tuple[ExecutionMessage, ...]:
        with self._lock:
            return tuple(self._dead_letters)

    @property
    def pending_count(self) -> int:
        return self._queue.qsize()

    @property
    def in_flight_count(self) -> int:
        with self._lock:
            return len(self._in_flight)
