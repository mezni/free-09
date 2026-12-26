from typing import Any
from urllib.parse import quote

import httpx


class PlatformApiError(Exception):
    """Raised when the Platform API cannot complete a request."""


class PlatformApiClient:
    def __init__(
        self,
        base_url: str,
        timeout_seconds: float = 30.0,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout_seconds = timeout_seconds

    async def list_agents(self) -> list[dict[str, Any]]:
        response = await self._request("GET", "/api/v1/agents")

        if not isinstance(response, list):
            raise PlatformApiError("The Platform API returned an invalid agent list.")

        return [agent for agent in response if isinstance(agent, dict)]

    async def execute_agent(
        self,
        agent_name: str,
        input_payload: dict[str, Any],
        requested_by: str,
    ) -> dict[str, Any]:
        encoded_name = quote(agent_name, safe="")

        response = await self._request(
            "POST",
            f"/api/v1/agents/{encoded_name}/executions",
            json={
                "input": input_payload,
                "requested_by": requested_by,
            },
        )

        if not isinstance(response, dict):
            raise PlatformApiError("The Platform API returned an invalid execution response.")

        return response

    async def _request(
        self,
        method: str,
        path: str,
        **kwargs: Any,
    ) -> Any:
        try:
            async with httpx.AsyncClient(
                base_url=self._base_url,
                timeout=self._timeout_seconds,
            ) as client:
                response = await client.request(
                    method,
                    path,
                    **kwargs,
                )

            if response.is_error:
                detail = self._extract_error(response)
                raise PlatformApiError(
                    f"Platform API returned HTTP {response.status_code}: {detail}"
                )

            return response.json()

        except httpx.RequestError as exc:
            raise PlatformApiError(
                f"Could not connect to Platform API at {self._base_url}."
            ) from exc
        except ValueError as exc:
            raise PlatformApiError("Platform API returned invalid JSON.") from exc

    @staticmethod
    def _extract_error(response: httpx.Response) -> str:
        try:
            body = response.json()
        except ValueError:
            return response.text[:500] or "Unknown API error."

        if isinstance(body, dict):
            detail = body.get("detail")
            if isinstance(detail, str):
                return detail

        return "Request could not be completed."
