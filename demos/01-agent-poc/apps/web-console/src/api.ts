export interface McpCallResponse {
  decision: "ALLOW" | "DENY";
  trace_id?: string;
  tool: string;
  digest?: string;
  sql_executed?: string;
  rows?: Record<string, unknown>[];
  branch?: string;
  detail?: string;
}

export interface CallParams {
  gatewayUrl: string;
  role: "analyst" | "developer" | "admin";
  tenantId: string;
  approvalDigest?: string;
  tool: "bi_query" | "git_pr";
  payload: Record<string, unknown>;
}

export async function invokeMcpTool(params: CallParams): Promise<{
  status: number;
  body: McpCallResponse;
}> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    "X-Agent-Role": params.role,
    "X-Tenant-Id": params.tenantId,
  };
  if (params.approvalDigest?.trim()) {
    headers["X-Approval-Digest"] = params.approvalDigest.trim();
  }

  const res = await fetch(`${params.gatewayUrl.replace(/\/$/, "")}/mcp/call`, {
    method: "POST",
    headers,
    body: JSON.stringify({ tool: params.tool, payload: params.payload }),
  });

  const body = (await res.json().catch(() => ({}))) as McpCallResponse;
  return { status: res.status, body };
}

