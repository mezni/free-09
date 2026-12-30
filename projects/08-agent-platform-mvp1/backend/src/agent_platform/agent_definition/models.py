from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class AgentCapability(StrEnum):
    CODE_ANALYSIS = "code_analysis"
    CODE_GENERATION = "code_generation"
    CODE_REVIEW = "code_review"
    DOCUMENTATION = "documentation"
    DATA_ANALYSIS = "data_analysis"


class ToolPermission(StrEnum):
    READ = "read"
    WRITE = "write"
    EXECUTE = "execute"


class HookEvent(StrEnum):
    BEFORE_EXECUTION = "before_execution"
    AFTER_EXECUTION = "after_execution"
    ON_ERROR = "on_error"
    BEFORE_TOOL_CALL = "before_tool_call"
    AFTER_TOOL_CALL = "after_tool_call"


class AgentTool(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(min_length=1, max_length=100, pattern=r"^[a-z][a-z0-9_]*$")
    description: str = Field(min_length=1, max_length=500)
    permissions: frozenset[ToolPermission] = Field(min_length=1)
    requires_approval: bool = False


class AgentHook(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    event: HookEvent
    handler: str = Field(
        min_length=1, max_length=200, pattern=r"^[a-zA-Z_][a-zA-Z0-9_.]*$"
    )


class AgentExecutionConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    timeout_seconds: int = Field(default=300, ge=1, le=3600)
    max_retries: int = Field(default=0, ge=0, le=3)
    requires_human_approval: bool = False


class AgentSecurityConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    network_access: bool = False
    allowed_domains: tuple[str, ...] = ()
    allow_sensitive_data: bool = False

    @model_validator(mode="after")
    def validate_network_policy(self) -> AgentSecurityConfig:
        if not self.network_access and self.allowed_domains:
            raise ValueError(
                "Allowed domains cannot be configured when network access is disabled."
            )
        return self


class AgentDefinition(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "1.0"

    name: str = Field(min_length=1, max_length=100)
    slug: str = Field(
        min_length=1,
        max_length=100,
        pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$",
    )
    description: str = Field(min_length=1, max_length=1000)

    version: str = Field(pattern=r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
    owner_team: str = Field(min_length=1, max_length=100)

    capabilities: frozenset[AgentCapability] = Field(min_length=1)
    tools: tuple[AgentTool, ...] = ()
    hooks: tuple[AgentHook, ...] = ()

    execution: AgentExecutionConfig = Field(default_factory=AgentExecutionConfig)
    security: AgentSecurityConfig = Field(default_factory=AgentSecurityConfig)

    @field_validator("tools")
    @classmethod
    def unique_tool_names(cls, tools: tuple[AgentTool, ...]) -> tuple[AgentTool, ...]:
        names = [tool.name for tool in tools]
        if len(names) != len(set(names)):
            raise ValueError("Tool names must be unique.")
        return tools

    @field_validator("hooks")
    @classmethod
    def unique_hook_events(cls, hooks: tuple[AgentHook, ...]) -> tuple[AgentHook, ...]:
        events = [hook.event for hook in hooks]
        if len(events) != len(set(events)):
            raise ValueError("Only one hook per event is allowed.")
        return hooks
