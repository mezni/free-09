import os
import httpx

CONTROL_PLANE_URL = os.getenv("CONTROL_PLANE_URL", "http://control-plane:8000")


async def call_tool(tool: str, payload: dict, headers: dict[str, str]) -> dict:
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.post(
            f"{CONTROL_PLANE_URL}/mcp/call",
            json={"tool": tool, "payload": payload},
            headers=headers,
        )
        resp.raise_for_status()
        return resp.json()
