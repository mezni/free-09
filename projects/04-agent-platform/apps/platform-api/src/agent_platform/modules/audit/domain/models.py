from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class ExecutionRecord:
    execution_id: str
    created_at: str
    agent: str
    status: str
    standards_version: str
    result: dict[str, Any]
