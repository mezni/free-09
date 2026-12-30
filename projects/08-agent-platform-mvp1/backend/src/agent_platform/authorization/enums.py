from enum import StrEnum


class Permission(StrEnum):
    AGENT_READ = "agent:read"
    AGENT_REGISTER = "agent:register"
    AGENT_VERSION_CREATE = "agent:version:create"
    AGENT_STATUS_CHANGE = "agent:status:change"
    AGENT_ARCHIVE = "agent:archive"

    EXECUTION_CREATE = "execution:create"
    EXECUTION_READ = "execution:read"
