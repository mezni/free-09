import httpx


class GitHubConnector:
    def __init__(self, token: str):
        self.base_url = "https://api.github.com"

        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
            },
            timeout=15,
        )

    async def list_repositories(self):
        response = await self.client.get("/user/repos")
        response.raise_for_status()
        return response.json()

    async def get_repository(self, owner: str, repo: str):
        response = await self.client.get(f"/repos/{owner}/{repo}")
        response.raise_for_status()
        return response.json()

    async def list_issues(self, owner: str, repo: str):
        response = await self.client.get(
            f"/repos/{owner}/{repo}/issues",
            params={"state": "open"},
        )
        response.raise_for_status()
        return response.json()

    async def read_file(
        self,
        owner: str,
        repo: str,
        path: str,
    ):
        response = await self.client.get(f"/repos/{owner}/{repo}/contents/{path}")
        response.raise_for_status()
        return response.json()

    async def close(self):
        await self.client.aclose()
