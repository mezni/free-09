from uuid import uuid4

import pytest

from agent_platform.domain.entities import TraceEvent
from agent_platform.domain.enums import TraceEventType


def test_create_trace_event() -> None:
    event = TraceEvent(
        tenant_id=uuid4(),
        team_id=uuid4(),
        execution_id=uuid4(),
        sequence=1,
        event_type=TraceEventType.STARTED,
        details={"worker": "worker-01"},
    )

    assert event.sequence == 1
    assert event.event_type == TraceEventType.STARTED


def test_trace_event_details_are_immutable() -> None:
    event = TraceEvent(
        tenant_id=uuid4(),
        team_id=uuid4(),
        execution_id=uuid4(),
        sequence=1,
        event_type=TraceEventType.STARTED,
        details={"worker": "worker-01"},
    )

    with pytest.raises(TypeError):
        event.details["worker"] = "worker-02"


def test_trace_event_requires_positive_sequence() -> None:
    with pytest.raises(ValueError):
        TraceEvent(
            tenant_id=uuid4(),
            team_id=uuid4(),
            execution_id=uuid4(),
            sequence=0,
            event_type=TraceEventType.STARTED,
        )
