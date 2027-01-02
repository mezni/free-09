from api.modules.teams.repo import TeamRepository


class TeamService:
    def __init__(self, repo: TeamRepository):
        self.repo = repo

    async def create_team(self, name: str, user_id: int):
        if not name.strip():
            raise ValueError("Team name cannot be empty")

        return await self.repo.create(name.strip(), user_id)

    async def get_user_teams(self, user_id: int):
        return await self.repo.get_user_teams(user_id)

    async def get_team(self, team_id: int, user_id: int):
        membership = await self.repo.is_member(team_id, user_id)

        if not membership:
            raise PermissionError("Access denied")

        return await self.repo.get_by_id(team_id)
