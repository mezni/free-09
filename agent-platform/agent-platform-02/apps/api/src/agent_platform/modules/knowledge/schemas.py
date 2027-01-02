from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class KnowledgeSource(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    type: Literal["filesystem"]
    path: str = Field(min_length=1)

    @field_validator("path")
    @classmethod
    def validate_relative_path(cls, value: str) -> str:
        from pathlib import PurePosixPath

        path = PurePosixPath(value)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError("source path must be a safe relative path")
        return value


class KnowledgeSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")
    supported_formats: list[Literal["md", "txt", "pdf"]] = Field(
        default_factory=lambda: ["md", "txt", "pdf"]
    )
    chunk_size: int = Field(default=1000, ge=100, le=10000)
    chunk_overlap: int = Field(default=150, ge=0, le=2000)


class KnowledgeManifest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    name: str = Field(min_length=1, max_length=120)
    description: str = Field(min_length=1, max_length=1000)
    version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    status: Literal["active", "disabled"]
    visibility: Literal["team_scoped"]
    sources: list[KnowledgeSource] = Field(min_length=1)
    settings: KnowledgeSettings = Field(default_factory=KnowledgeSettings)


class KnowledgeSummary(KnowledgeManifest):
    teams: list[str] = Field(default_factory=list)
    agents: list[str] = Field(default_factory=list)
    document_count: int = Field(default=0, ge=0)
