from dataclasses import dataclass
from datetime import datetime
from typing import Any
from uuid import UUID


@dataclass(frozen=True, slots=True)
class ExecutionRecord:
    id: UUID
    agent_name: str
    agent_version: str
    requested_by: str
    status: str
    input_payload: dict[str, Any]
    result: dict[str, Any] | None
    error_message: str | None
    created_at: datetime | None
