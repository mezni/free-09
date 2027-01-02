from pydantic import BaseModel, ConfigDict, Field


class UserAssignment(BaseModel):
    model_config = ConfigDict(extra="forbid")
    team: str
    role: str


class TeamDefinition(BaseModel):
    model_config = ConfigDict(extra="forbid")
    repos: list[str] = Field(default_factory=list)
    agents: list[str] = Field(default_factory=list)
    knowledge: list[str] = Field(default_factory=list)


class TeamsConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")
    users: dict[str, UserAssignment]
    teams: dict[str, TeamDefinition]


class TeamSummary(BaseModel):
    id: str
    members_count: int
    repos: list[str]
    agents: list[str]
    knowledge: list[str]


class TeamMember(BaseModel):
    username: str
    role: str


class TeamDetail(TeamSummary):
    members: list[TeamMember]
