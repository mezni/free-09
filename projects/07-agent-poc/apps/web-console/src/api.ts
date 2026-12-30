export type AgentRole = "analyst" | "developer" | "admin";
export type McpTool = "bi_query" | "git_pr";

export interface McpCallResponse {
  decision?: "ALLOW" | "DENY";
  trace_id?: string;
  tool?: string;
  digest?: string;
  sql_executed?: string;
  rows?: Record<string, unknown>[];
  branch?: string;
  detail?: string;
}

export interface InvokeMcpParams {
  gatewayUrl: string;
  role: AgentRole;
  tenantId: string;
  tool: McpTool;
  payload: Record<string, unknown>;
  approvalDigest?: string;
}

export interface InvokeMcpResult {
  status: number;
  body: McpCallResponse;
}

export async function invokeMcpCall(params: InvokeMcpParams): Promise<InvokeMcpResult> {
  const baseUrl = params.gatewayUrl.trim().replace(/\/+$/, "");
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    "X-Agent-Role": params.role,
    "X-Tenant-Id": params.tenantId.trim(),
  };

  const digest = params.approvalDigest?.trim();
  if (digest) {
    headers["X-Approval-Digest"] = digest;
  }

  const response = await fetch(`${baseUrl}/mcp/call`, {
    method: "POST",
    headers,
    body: JSON.stringify({
      tool: params.tool,
      payload: params.payload,
    }),
  });

  const body = (await response.json().catch(() => ({}))) as McpCallResponse;
  return { status: response.status, body };
}

export interface AuditEntry {
  timestamp: string;
  trace_id: string;
  role: string;
  tenant_id: string;
  tool: string;
  decision: "ALLOW" | "DENY";
  reason: string;
  digest: string;
  prev_hash: string;
  entry_hash: string;
  extra?: Record<string, unknown>;
}

export interface AuditRecentResponse {
  chain_valid: boolean;
  chain_status: string;
  total_entries: number;
  entries: AuditEntry[];
}

export async function fetchRecentAudit(
  gatewayUrl: string,
  limit = 20
): Promise<AuditRecentResponse> {
  const baseUrl = gatewayUrl.trim().replace(/\/+$/, "");
  const response = await fetch(`${baseUrl}/audit/recent?limit=${limit}`);
  if (!response.ok) {
    throw new Error(`Audit fetch failed (HTTP ${response.status})`);
  }
  return (await response.json()) as AuditRecentResponse;
}

export interface LogRecord {
  timestamp: string;
  level: "INFO" | "WARN" | "ERROR";
  trace_id: string;
  message: string;
}

export async function fetchRecentLogs(gatewayUrl: string, lines = 50): Promise<LogRecord[]> {
  const baseUrl = gatewayUrl.trim().replace(/\/+$/, "");
  const response = await fetch(`${baseUrl}/logs/recent?lines=${lines}`);
  if (!response.ok) {
    throw new Error(`Logs fetch failed (HTTP ${response.status})`);
  }
  const data = (await response.json()) as { lines?: LogRecord[] };
  return data.lines ?? [];
}

export function subscribeAuditStream(
  gatewayUrl: string,
  onAudit: (entry: AuditEntry) => void,
  onStatus?: (status: { chain_valid: boolean; chain_status: string; total_entries: number }) => void,
  onError?: () => void
): () => void {
  const baseUrl = gatewayUrl.trim().replace(/\/+$/, "");
  const es = new EventSource(`${baseUrl}/audit/stream?limit=20`);

  es.addEventListener("status", (ev) => {
    try {
      onStatus?.(JSON.parse((ev as MessageEvent).data));
    } catch {
      // ignore malformed frame
    }
  });

  es.addEventListener("audit", (ev) => {
    try {
      onAudit(JSON.parse((ev as MessageEvent).data) as AuditEntry);
    } catch {
      // ignore malformed frame
    }
  });

  es.onerror = () => {
    onError?.();
  };

  return () => es.close();
}

