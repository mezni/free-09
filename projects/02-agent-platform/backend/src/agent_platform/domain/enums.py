from enum import StrEnum


class AgentStatus(StrEnum):
    DRAFT = "draft"
    PUBLISHED = "published"
    DEPRECATED = "deprecated"
    DISABLED = "disabled"


class ExecutionStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"


class FindingSeverity(StrEnum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class TraceEventType(StrEnum):
    EXECUTION_CREATED = "execution.created"
    POLICY_CHECK_STARTED = "policy.check.started"
    POLICY_CHECK_PASSED = "policy.check.passed"
    POLICY_CHECK_FAILED = "policy.check.failed"
    AGENT_STARTED = "agent.started"
    AGENT_COMPLETED = "agent.completed"
    AGENT_FAILED = "agent.failed"
    EXECUTION_COMPLETED = "execution.completed"
