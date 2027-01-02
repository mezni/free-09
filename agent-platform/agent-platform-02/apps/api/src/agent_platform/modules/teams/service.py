from agent_platform.modules.teams.repository import TeamsConfigRepository
from agent_platform.modules.teams.schemas import TeamDetail, TeamMember, TeamSummary


class TeamsService:
    def __init__(self, repository: TeamsConfigRepository):
        self.repository = repository

    def list_teams(self) -> list[TeamSummary]:
        config = self.repository.load()
        return [
            TeamSummary(
                id=team_id,
                members_count=sum(u.team == team_id for u in config.users.values()),
                **team.model_dump(),
            )
            for team_id, team in sorted(config.teams.items())
        ]

    def get_team(self, team_id: str) -> TeamDetail | None:
        config = self.repository.load()
        team = config.teams.get(team_id)
        if team is None:
            return None
        members = [
            TeamMember(username=name, role=user.role)
            for name, user in sorted(config.users.items())
            if user.team == team_id
        ]
        return TeamDetail(
            id=team_id, members_count=len(members), members=members, **team.model_dump()
        )
