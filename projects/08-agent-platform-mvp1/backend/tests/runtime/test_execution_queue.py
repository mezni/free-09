from uuid import uuid4

import pytest

from agent_platform.application.runtime.execution_queue import (
    ExecutionMessage,
)
from agent_platform.infrastructure.messaging.memory.execution_queue import (
    InMemoryExecutionQueue,
)


def create_message() -> ExecutionMessage:
    return ExecutionMessage.create(
        execution_id=uuid4(),
        tenant_id=uuid4(),
    )


def test_publish_and_receive_message() -> None:
    queue = InMemoryExecutionQueue()
    message = create_message()

    queue.publish(message)

    delivery = queue.receive(timeout_seconds=0.1)

    assert delivery is not None
    assert delivery.message == message
    assert queue.pending_count == 0
    assert queue.in_flight_count == 1


def test_acknowledge_message() -> None:
    queue = InMemoryExecutionQueue()
    queue.publish(create_message())

    delivery = queue.receive(timeout_seconds=0.1)

    assert delivery is not None

    queue.acknowledge(delivery.receipt_id)

    assert queue.in_flight_count == 0


def test_reject_and_requeue_message() -> None:
    queue = InMemoryExecutionQueue()
    message = create_message()
    queue.publish(message)

    delivery = queue.receive(timeout_seconds=0.1)

    assert delivery is not None

    queue.reject(delivery.receipt_id, requeue=True)

    assert queue.pending_count == 1
    assert queue.in_flight_count == 0

    redelivery = queue.receive(timeout_seconds=0.1)

    assert redelivery is not None
    assert redelivery.message == message


def test_reject_without_requeue_moves_to_dead_letters() -> None:
    queue = InMemoryExecutionQueue()
    message = create_message()
    queue.publish(message)

    delivery = queue.receive(timeout_seconds=0.1)

    assert delivery is not None

    queue.reject(delivery.receipt_id, requeue=False)

    assert queue.pending_count == 0
    assert queue.in_flight_count == 0
    assert queue.dead_letters == (message,)


def test_receive_returns_none_when_queue_is_empty() -> None:
    queue = InMemoryExecutionQueue()

    assert queue.receive(timeout_seconds=0.01) is None


def test_acknowledging_unknown_receipt_fails() -> None:
    queue = InMemoryExecutionQueue()

    with pytest.raises(ValueError, match="Unknown"):
        queue.acknowledge(uuid4())


def test_rejecting_unknown_receipt_fails() -> None:
    queue = InMemoryExecutionQueue()

    with pytest.raises(ValueError, match="Unknown"):
        queue.reject(uuid4())


def test_negative_timeout_fails() -> None:
    queue = InMemoryExecutionQueue()

    with pytest.raises(ValueError, match="timeout_seconds"):
        queue.receive(timeout_seconds=-1)
