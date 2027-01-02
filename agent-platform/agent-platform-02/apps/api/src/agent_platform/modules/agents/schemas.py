from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class AgentSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")
    timeout_seconds: int = Field(default=300, ge=1, le=86400)
    max_retries: int = Field(default=1, ge=0, le=10)


class AgentManifest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    name: str = Field(min_length=1, max_length=120)
    description: str = Field(min_length=1, max_length=1000)
    version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    status: Literal["draft", "published", "deprecated", "archived"]
    runtime: Literal["python"]
    entrypoint: str = Field(min_length=3)
    owner: str = Field(min_length=1)
    capabilities: list[str] = Field(default_factory=list)
    repositories: list[str] = Field(default_factory=list)
    knowledge: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    settings: AgentSettings = Field(default_factory=AgentSettings)

    @field_validator("entrypoint")
    @classmethod
    def validate_entrypoint(cls, value: str) -> str:
        if ":" not in value:
            raise ValueError("entrypoint must use the 'module:ClassName' format")
        return value


class AgentSummary(AgentManifest):
    pass
