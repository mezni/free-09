from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class AgentExecutionResult:
    status: str
    findings: list[dict[str, Any]]
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {
            "status": self.status,
            "findings": self.findings,
        }
        if self.error is not None:
            result["error"] = self.error
        return result
