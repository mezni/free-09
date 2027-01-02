from api.modules.integrations.connectors.github import (
    GitHubConnector,
)


class GitHubService:
    def __init__(self, connector: GitHubConnector):
        self.connector = connector

    async def list_repositories(self):
        repositories = await self.connector.list_repositories()

        return [
            {
                "name": repo["name"],
                "full_name": repo["full_name"],
                "private": repo["private"],
                "url": repo["html_url"],
            }
            for repo in repositories
        ]

    async def list_issues(self, owner: str, repo: str):
        return await self.connector.list_issues(owner, repo)

    async def read_file(self, owner: str, repo: str, path: str):
        return await self.connector.read_file(owner, repo, path)
