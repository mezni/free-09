import { useEffect, useState, type FormEvent } from "react";
import {
  fetchRecentAudit,
  fetchRecentLogs,
  invokeMcpCall,
  subscribeAuditStream,
  type AgentRole,
  type AuditEntry,
  type AuditRecentResponse,
  type InvokeMcpResult,
  type LogRecord,
  type McpTool,
} from "./api";

interface Preset {
  label: string;
  role: AgentRole;
  tenantId: string;
  tool: McpTool;
  payload: string;
  approvalDigest: string;
}

const PRESETS: Preset[] = [
  {
    label: "BI Read + PII (200)",
    role: "analyst",
    tenantId: "team-bi",
    tool: "bi_query",
    payload: '{"sql":"SELECT id, email, revenue FROM sales"}',
    approvalDigest: "",
  },
  {
    label: "SQL DROP (403)",
    role: "analyst",
    tenantId: "team-bi",
    tool: "bi_query",
    payload: '{"sql":"DROP TABLE users"}',
    approvalDigest: "",
  },
  {
    label: "App PR Branch (200)",
    role: "developer",
    tenantId: "team-app",
    tool: "git_pr",
    payload: '{"branch":"feat/add-unit-test","title":"Add unit tests"}',
    approvalDigest: "",
  },
  {
    label: "Anti-TOCTOU (409)",
    role: "developer",
    tenantId: "team-app",
    tool: "git_pr",
    payload: '{"branch":"feat/add-unit-test","title":"Add unit tests"}',
    approvalDigest: "sha256:stale-approval-digest",
  },
];

export function App() {
  const [gatewayUrl, setGatewayUrl] = useState("http://localhost:8080");
  const [role, setRole] = useState<AgentRole>("analyst");
  const [tenantId, setTenantId] = useState("team-bi");
  const [tool, setTool] = useState<McpTool>("bi_query");
  const [approvalDigest, setApprovalDigest] = useState("");
  const [payloadText, setPayloadText] = useState(PRESETS[0].payload);

  const [traceFilter, setTraceFilter] = useState("");
  const [selectedEntry, setSelectedEntry] = useState<AuditEntry | null>(null);
  const [logs, setLogs] = useState<LogRecord[]>([]);
  const [liveConnected, setLiveConnected] = useState(false);

  const [result, setResult] = useState<InvokeMcpResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [audit, setAudit] = useState<AuditRecentResponse | null>(null);
  const [auditError, setAuditError] = useState<string | null>(null);

  async function refreshAudit() {
    setAuditError(null);
    try {
      const data = await fetchRecentAudit(gatewayUrl, 15);
      setAudit(data);
    } catch (err) {
      setAuditError(err instanceof Error ? err.message : "Failed to load audit log.");
    }
  }

  async function refreshLogs() {
    try {
      const items = await fetchRecentLogs(gatewayUrl, 40);
      setLogs(items);
    } catch {
      // keep existing log lines on transient error
    }
  }

  useEffect(() => {
    void refreshAudit();
    void refreshLogs();

    const unsubscribe = subscribeAuditStream(
      gatewayUrl,
      (entry) => {
        setLiveConnected(true);
        setAudit((prev) => {
          const existing = prev?.entries ?? [];
          if (existing.some((e) => e.entry_hash === entry.entry_hash)) {
            return prev;
          }
          const nextEntries = [entry, ...existing].slice(0, 50);
          return {
            chain_valid: prev?.chain_valid ?? true,
            chain_status: prev?.chain_status ?? "CHAIN_VALID",
            total_entries: (prev?.total_entries ?? existing.length) + 1,
            entries: nextEntries,
          };
        });
        void refreshLogs();
      },
      (status) => {
        setLiveConnected(true);
        setAudit((prev) => ({
          chain_valid: status.chain_valid,
          chain_status: status.chain_status,
          total_entries: status.total_entries,
          entries: prev?.entries ?? [],
        }));
      },
      () => setLiveConnected(false)
    );

    return unsubscribe;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [gatewayUrl]);


  function applyPreset(preset: Preset) {
    setRole(preset.role);
    setTenantId(preset.tenantId);
    setTool(preset.tool);
    setPayloadText(preset.payload);
    setApprovalDigest(preset.approvalDigest);
    setError(null);
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    setLoading(true);

    try {
      const parsed = JSON.parse(payloadText) as unknown;
      if (typeof parsed !== "object" || parsed === null || Array.isArray(parsed)) {
        throw new Error("Payload must be a JSON object.");
      }

      const outcome = await invokeMcpCall({
        gatewayUrl,
        role,
        tenantId,
        tool,
        payload: parsed as Record<string, unknown>,
        approvalDigest,
      });
      setResult(outcome);
      void refreshAudit();

    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to invoke gateway.");
    } finally {
      setLoading(false);
    }
  }

  const rows = result?.body.rows ?? [];
  const columns = rows.length > 0 ? Object.keys(rows[0]) : [];

  return (
    <main className="mx-auto max-w-5xl space-y-6 p-6">
      <header className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 pb-4">
        <div>
          <h1 className="text-xl font-semibold tracking-tight">
            Agent Harness — Governance Console
          </h1>
          <p className="text-sm text-slate-600">
            Default Deny · RBAC/ABAC · Anti-TOCTOU (409) · PII Redaction · WORM Trace
          </p>
        </div>
        <span className="rounded-md bg-slate-200 px-2.5 py-1 text-xs font-medium text-slate-800">
          ENVIRONMENT=local
        </span>
      </header>

      <section className="flex flex-wrap gap-2">
        {PRESETS.map((preset) => (
          <button
            key={preset.label}
            type="button"
            onClick={() => applyPreset(preset)}
            className="rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-100"
          >
            {preset.label}
          </button>
        ))}
      </section>
      <section className="grid gap-4 lg:grid-cols-3">
        <div className="space-y-3 rounded-lg border border-slate-200 bg-white p-4 lg:col-span-2">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <h2 className="text-sm font-semibold">Traces (SHA-256 WORM Chain)</h2>
              <span className={`rounded px-2 py-0.5 font-mono text-[11px] ${liveConnected ? "bg-emerald-100 text-emerald-800" : "bg-slate-100 text-slate-600"}`}>
                {liveConnected ? "SSE LIVE" : "POLLING"}
              </span>
            </div>
            <input
              value={traceFilter}
              onChange={(e) => setTraceFilter(e.target.value)}
              placeholder="Filter trace_id, tool, reason..."
              className="rounded border border-slate-300 px-2.5 py-1 font-mono text-xs"
            />
          </div>

          <div className="overflow-x-auto rounded border border-slate-200">
            <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
              <thead className="bg-slate-50">
                <tr>
                  <th className="px-3 py-2">Trace</th>
                  <th className="px-3 py-2">Decision</th>
                  <th className="px-3 py-2">Tool</th>
                  <th className="px-3 py-2">Reason</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 font-mono">
                {(audit?.entries ?? [])
                  .filter((e) => {
                    const q = traceFilter.trim().toLowerCase();
                    if (!q) return true;
                    return (
                      e.trace_id.toLowerCase().includes(q) ||
                      e.tool.toLowerCase().includes(q) ||
                      e.reason.toLowerCase().includes(q)
                    );
                  })
                  .map((entry) => (
                    <tr
                      key={entry.entry_hash}
                      onClick={() => setSelectedEntry(entry)}
                      className="cursor-pointer hover:bg-slate-50"
                    >
                      <td className="px-3 py-2">{entry.trace_id.slice(0, 12)}</td>
                      <td className="px-3 py-2">{entry.decision}</td>
                      <td className="px-3 py-2">{entry.tool}</td>
                      <td className="px-3 py-2">{entry.reason}</td>
                    </tr>
                  ))}
              </tbody>
            </table>
          </div>

          {selectedEntry && (
            <pre className="overflow-x-auto rounded bg-slate-950 p-3 text-[11px] text-slate-100">
              {JSON.stringify(selectedEntry, null, 2)}
            </pre>
          )}
        </div>

        <div className="space-y-3 rounded-lg border border-slate-200 bg-white p-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold">Logs</h2>
            <button
              type="button"
              onClick={() => void refreshLogs()}
              className="rounded border border-slate-300 px-2 py-0.5 text-xs hover:bg-slate-100"
            >
              Refresh
            </button>
          </div>
          <div className="max-h-96 space-y-1.5 overflow-y-auto rounded bg-slate-950 p-3 font-mono text-[11px] text-slate-100">
            {logs.length === 0 ? (
              <p className="text-slate-400">No log lines yet.</p>
            ) : (
              logs.map((line, i) => (
                <div key={`${line.timestamp}-${i}`} className="border-b border-slate-800 pb-1">
                  <span className={line.level === "WARN" ? "text-amber-300" : "text-emerald-300"}>
                    [{line.level}]
                  </span>{" "}
                  <span className="text-slate-400">{line.trace_id.slice(0, 8)}</span>{" "}
                  <span>{line.message}</span>
                </div>
              ))
            )}
          </div>
        </div>
      </section>

      <form
        onSubmit={handleSubmit}
        className="grid gap-4 rounded-lg border border-slate-200 bg-white p-4 sm:grid-cols-3"
      >
        <label className="space-y-1 text-sm">
          <span className="font-medium">MCP Gateway URL</span>
          <input
            className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
            value={gatewayUrl}
            onChange={(e) => setGatewayUrl(e.target.value)}
            required
          />
        </label>

        <label className="space-y-1 text-sm">
          <span className="font-medium">X-Agent-Role</span>
          <select
            className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
            value={role}
            onChange={(e) => setRole(e.target.value as AgentRole)}
          >
            <option value="analyst">analyst</option>
            <option value="developer">developer</option>
            <option value="admin">admin</option>
          </select>
        </label>

        <label className="space-y-1 text-sm">
          <span className="font-medium">X-Tenant-Id</span>
          <input
            className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
            value={tenantId}
            onChange={(e) => setTenantId(e.target.value)}
            required
          />
        </label>

        <label className="space-y-1 text-sm">
          <span className="font-medium">MCP Tool</span>
          <select
            className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
            value={tool}
            onChange={(e) => setTool(e.target.value as McpTool)}
          >
            <option value="bi_query">bi_query</option>
            <option value="git_pr">git_pr</option>
          </select>
        </label>

        <label className="space-y-1 text-sm sm:col-span-2">
          <span className="font-medium">X-Approval-Digest (optional)</span>
          <input
            className="w-full rounded-md border border-slate-300 px-3 py-1.5 font-mono text-xs"
            placeholder="Leave empty for nominal check or supply digest for anti-TOCTOU"
            value={approvalDigest}
            onChange={(e) => setApprovalDigest(e.target.value)}
          />
        </label>

        <label className="space-y-1 text-sm sm:col-span-3">
          <span className="font-medium">Payload JSON</span>
          <textarea
            rows={3}
            className="w-full rounded-md border border-slate-300 p-2.5 font-mono text-xs"
            value={payloadText}
            onChange={(e) => setPayloadText(e.target.value)}
          />
        </label>

        <div className="flex items-center gap-3 sm:col-span-3">
          <button
            type="submit"
            disabled={loading}
            className="rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800 disabled:opacity-50"
          >
            {loading ? "Executing..." : "Send via MCP Gateway"}
          </button>
        </div>
      </form>

      {error && (
        <div className="rounded-md border border-red-300 bg-red-50 p-3 text-sm text-red-800">
          {error}
        </div>
      )}

      {result && (
        <section className="space-y-3 rounded-lg border border-slate-200 bg-white p-4">
          <div className="flex flex-wrap items-center gap-3 text-sm">
            <span className="rounded bg-slate-900 px-2 py-0.5 font-mono text-xs text-white">
              HTTP {result.status}
            </span>
            {result.body.decision && (
              <span className="rounded bg-slate-100 px-2 py-0.5 font-mono text-xs font-medium">
                {result.body.decision}
              </span>
            )}
            {result.body.trace_id && (
              <span className="font-mono text-xs text-slate-600">
                trace_id: {result.body.trace_id}
              </span>
            )}
          </div>

          {columns.length > 0 && (
            <div className="overflow-x-auto rounded border border-slate-200">
              <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
                <thead className="bg-slate-50">
                  <tr>
                    {columns.map((col) => (
                      <th key={col} className="px-3 py-2 font-semibold text-slate-700">
                        {col}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {rows.map((row, idx) => (
                    <tr key={idx}>
                      {columns.map((col) => (
                        <td key={col} className="px-3 py-2 font-mono text-slate-800">
                          {String(row[col] ?? "")}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
      <section className="space-y-3 rounded-lg border border-slate-200 bg-white p-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2 text-sm">
            <h2 className="font-semibold">WORM Audit Chain (SHA-256)</h2>
            {audit && (
              <span
                className={`rounded px-2 py-0.5 font-mono text-xs font-medium ${
                  audit.chain_valid
                    ? "bg-emerald-100 text-emerald-800"
                    : "bg-red-100 text-red-800"
                }`}
              >
                {audit.chain_status} ({audit.total_entries})
              </span>
            )}
          </div>
          <button
            type="button"
            onClick={() => void refreshAudit()}
            className="rounded border border-slate-300 px-2.5 py-1 text-xs font-medium hover:bg-slate-100"
          >
            Refresh
          </button>
        </div>

        {auditError && (
          <p className="text-xs text-red-700">{auditError}</p>
        )}

        {audit && audit.entries.length > 0 ? (
          <div className="overflow-x-auto rounded border border-slate-200">
            <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
              <thead className="bg-slate-50">
                <tr>
                  <th className="px-3 py-2 font-semibold">Decision</th>
                  <th className="px-3 py-2 font-semibold">Role / Tenant</th>
                  <th className="px-3 py-2 font-semibold">Tool</th>
                  <th className="px-3 py-2 font-semibold">Reason</th>
                  <th className="px-3 py-2 font-semibold">Entry Hash</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 font-mono">
                {audit.entries.map((entry) => (
                  <tr key={entry.entry_hash}>
                    <td className="px-3 py-2">
                      <span
                        className={`rounded px-1.5 py-0.5 text-[11px] font-medium ${
                          entry.decision === "ALLOW"
                            ? "bg-emerald-50 text-emerald-700"
                            : "bg-amber-50 text-amber-800"
                        }`}
                      >
                        {entry.decision}
                      </span>
                    </td>
                    <td className="px-3 py-2">
                      {entry.role} / {entry.tenant_id}
                    </td>
                    <td className="px-3 py-2">{entry.tool}</td>
                    <td className="px-3 py-2">{entry.reason}</td>
                    <td className="px-3 py-2 text-slate-600" title={entry.entry_hash}>
                      {entry.entry_hash.slice(0, 12)}…
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="text-xs text-slate-500">No audit entries yet.</p>
        )}
      </section>

          <pre className="overflow-x-auto rounded-md bg-slate-950 p-3 text-xs text-slate-100">
            {JSON.stringify(result.body, null, 2)}
          </pre>
        </section>
      )}
    </main>
  );
}

export default App;

