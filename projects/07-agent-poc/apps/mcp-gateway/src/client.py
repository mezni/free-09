from __future__ import annotations

import os
from typing import Any

import httpx


class ControlPlaneClient:
    def __init__(self, base_url: str | None = None, timeout_s: float = 10.0) -> None:
        self.base_url = (
            base_url or os.getenv("CONTROL_PLANE_URL", "http://control-plane:8000")
        ).rstrip("/")
        self.timeout_s = timeout_s

    def forward_call(
        self,
        *,
        tool: str,
        payload: dict[str, Any],
        x_agent_role: str | None,
        x_tenant_id: str | None,
        x_approval_digest: str | None = None,
        x_trace_id: str | None = None,
    ) -> tuple[int, dict[str, Any]]:
        headers: dict[str, str] = {"Content-Type": "application/json"}
        if x_agent_role:
            headers["X-Agent-Role"] = x_agent_role
        if x_tenant_id:
            headers["X-Tenant-Id"] = x_tenant_id
        if x_approval_digest:
            headers["X-Approval-Digest"] = x_approval_digest
        if x_trace_id:
            headers["X-Trace-Id"] = x_trace_id

        with httpx.Client(timeout=self.timeout_s) as client:
            response = client.post(
                f"{self.base_url}/mcp/call",
                headers=headers,
                json={"tool": tool, "payload": payload},
            )
        body = response.json() if response.content else {}
        return response.status_code, body

    def fetch_recent_audit(self, limit: int = 20) -> tuple[int, dict[str, Any]]:
        with httpx.Client(timeout=self.timeout_s) as client:
            response = client.get(
                f"{self.base_url}/audit/recent",
                params={"limit": limit},
            )
        body = response.json() if response.content else {}
        return response.status_code, body
