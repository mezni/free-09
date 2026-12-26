from dataclasses import dataclass, field

from agent_platform.domain.enums import FindingSeverity
from agent_platform.domain.exceptions import InvalidAgentResultError


@dataclass(frozen=True, slots=True)
class Finding:
    rule_id: str
    message: str
    severity: FindingSeverity
    file_path: str | None = None
    line_number: int | None = None
    recommendation: str | None = None

    def __post_init__(self) -> None:
        if not self.rule_id.strip():
            raise InvalidAgentResultError("Finding rule_id cannot be empty.")

        if not self.message.strip():
            raise InvalidAgentResultError("Finding message cannot be empty.")

        if self.line_number is not None and self.line_number < 1:
            raise InvalidAgentResultError("Finding line_number must be positive.")


@dataclass(frozen=True, slots=True)
class AgentResult:
    status: str
    summary: str
    findings: tuple[Finding, ...] = field(default_factory=tuple)
    metadata: dict[str, str | int | float | bool | None] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.status not in {"succeeded", "failed"}:
            raise InvalidAgentResultError("Result status must be 'succeeded' or 'failed'.")

        if not self.summary.strip():
            raise InvalidAgentResultError("Result summary cannot be empty.")

    @property
    def finding_count(self) -> int:
        return len(self.findings)

    def count_by_severity(self, severity: FindingSeverity) -> int:
        return sum(finding.severity == severity for finding in self.findings)
