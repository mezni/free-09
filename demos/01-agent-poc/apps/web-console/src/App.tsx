import { useState, useRef } from "react";
import React from "react";
import { invokeMcpTool, type McpCallResponse } from "./api";

export function App() {
  const [gatewayUrl, setGatewayUrl] = useState("http://localhost:8080");
  const [role, setRole] = useState<"analyst" | "developer" | "admin">("analyst");
  const [tenantId, setTenantId] = useState("team-bi");
  const [tool, setTool] = useState<"bi_query" | "git_pr">("bi_query");
  const [approvalDigest, setApprovalDigest] = useState("");
  const [payloadText, setPayloadText] = useState(
    '{"sql":"SELECT id, email, revenue FROM sales"}'
  );
  const [status, setStatus] = useState<number | null>(null);
  const [result, setResult] = useState<McpCallResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const payload = JSON.parse(payloadText) as Record<string, unknown>;
      const out = await invokeMcpTool({
        gatewayUrl,
        role,
        tenantId,
        approvalDigest,
        tool,
        payload,
      });
      setStatus(out.status);
      setResult(out.body);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Request failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="mx-auto max-w-4xl space-y-6 p-6 font-sans">
      <header className="flex items-center justify-between border-b pb-4">
        <div>
          <h1 className="text-xl font-semibold">Agent Harness — Governance Console</h1>
          <p className="text-sm text-slate-600">
            Default Deny · Anti-TOCTOU · PII Masking · WORM Trace Check
          </p>
        </div>
        <span className="rounded bg-slate-100 px-2.5 py-1 text-xs font-medium">
          POC Local
        </span>
      </header>

      <form onSubmit={onSubmit} className="grid gap-4 rounded-lg border p-4 sm:grid-cols-3">
        <label className="space-y-1 text-sm">
          <span className="font-medium">Gateway URL</span>
          <input
            className="w-full rounded border px-2.5 py-1.5"
            value={gatewayUrl}
            onChange={(e) => setGatewayUrl(e.target.value)}
          />
        </label>
        <label className="space-y-1 text-sm">
          <span className="font-medium">Role</span>
          <select
            className="w-full rounded border px-2.5 py-1.5"
            value={role}
            onChange={(e) => setRole(e.target.value as "analyst" | "developer" | "admin")}
          >
            <option value="analyst">analyst</option>
            <option value="developer">developer</option>
            <option value="admin">admin</option>
          </select>
        </label>
        <label className="space-y-1 text-sm">
          <span className="font-medium">Tenant ID</span>
          <input
            className="w-full rounded border px-2.5 py-1.5"
            value={tenantId}
            onChange={(e) => setTenantId(e.target.value)}
          />
        </label>
        <label className="space-y-1 text-sm">
          <span className="font-medium">Tool</span>
          <select
            className="w-full rounded border px-2.5 py-1.5"
            value={tool}
            onChange={(e) => {
              const next = e.target.value as "bi_query" | "git_pr";
              setTool(next);
              setPayloadText(
                next === "bi_query"
                  ? '{"sql":"SELECT id, email, revenue FROM sales"}'
                  : '{"branch":"feat/add-unit-test"}'
              );
            }}
          >
            <option value="bi_query">bi_query</option>
            <option value="git_pr">git_pr</option>
          </select>
        </label>
        <label className="space-y-1 text-sm sm:col-span-2">
          <span className="font-medium">X-Approval-Digest (optional, test 409)</span>
          <input
            className="w-full rounded border px-2.5 py-1.5 font-mono text-xs"
            placeholder="stale-digest"
            value={approvalDigest}
            onChange={(e) => setApprovalDigest(e.target.value)}
          />
        </label>
        <label className="space-y-1 text-sm sm:col-span-3">
          <span className="font-medium">Payload JSON</span>
          <textarea
            rows={3}
            className="w-full rounded border p-2.5 font-mono text-xs"
            value={payloadText}
            onChange={(e) => setPayloadText(e.target.value)}
          />
        </label>
        <div className="sm:col-span-3">
          <button
            type="submit"
            disabled={loading}
            className="rounded bg-slate-900 px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
          >
            {loading ? "Sending..." : "Execute via MCP Gateway"}
          </button>
        </div>
      </form>

      {error && (
        <div className="rounded border border-red-300 bg-red-50 p-3 text-sm text-red-800">
          {error}
        </div>
      )}

      {status !== null && (
        <section className="space-y-2 rounded-lg border p-4">
          <div className="flex items-center gap-3 text-sm">
            <span className="font-semibold">HTTP {status}</span>
            {result?.trace_id && (
              <span className="font-mono text-xs text-slate-600">
                trace_id: {result.trace_id}
              </span>
            )}
          </div>
          <pre className="overflow-x-auto rounded bg-slate-950 p-3 text-xs text-slate-100">
            {JSON.stringify(result, null, 2)}
          </pre>
        </section>
      )}
    </main>
  );
}

export default App;

