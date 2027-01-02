import { useEffect, useState } from 'react';
import { AlertCircle, Bot, Clock3, GitBranch, RefreshCw, ShieldCheck } from 'lucide-react';
import { agentsApi, type Agent } from '../../shared/api';

const titleCase = (value: string) => value.replaceAll('-', ' ').replace(/\b\w/g, c => c.toUpperCase());

export function AgentsPage() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [selected, setSelected] = useState<Agent | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  async function load(agentId?: string) {
    setLoading(true);
    setError('');
    try {
      const items = await agentsApi.list();
      setAgents(items);
      const nextId = agentId ?? selected?.id ?? items[0]?.id;
      setSelected(nextId ? items.find(item => item.id === nextId) ?? await agentsApi.get(nextId) : null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to load agents');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { void load(); }, []);

  return <div className="page-content">
    <div className="page-heading">
      <div><div className="eyebrow">AGENT CATALOG</div><h1>Agents</h1><p>Discover registered agents and inspect their capabilities and execution metadata.</p></div>
      <button className="button secondary" onClick={() => void load()}><RefreshCw size={15}/> Refresh</button>
    </div>
    {error && <div className="error-banner"><AlertCircle size={17}/>{error}<span>Check that the API is running.</span></div>}
    <div className="agent-layout">
      <section className="panel agent-list-panel">
        <div className="panel-heading"><div><h2>Registered agents</h2><p>{agents.length} manifests discovered</p></div><span className="count-pill">{agents.length}</span></div>
        {loading && agents.length === 0 ? <div className="empty-state">Loading agents…</div> : agents.map(agent => <button key={agent.id} className={`agent-list-item ${selected?.id === agent.id ? 'active' : ''}`} onClick={() => setSelected(agent)}>
          <span className="agent-avatar"><Bot size={17}/></span><span className="agent-list-copy"><strong>{agent.name}</strong><small>{agent.id} · v{agent.version}</small></span><span className={`agent-status ${agent.status}`}>{agent.status}</span>
        </button>)}
        {!loading && agents.length === 0 && <div className="empty-state">No agent manifests found in the agents directory.</div>}
      </section>
      <section className="agent-detail-column">
        {selected ? <>
          <div className="panel agent-overview">
            <div className="detail-title"><div><div className="eyebrow">AGENT MANIFEST</div><h2>{selected.name}</h2><p>{selected.description}</p></div><span className={`agent-status ${selected.status}`}>{selected.status}</span></div>
            <div className="agent-meta-grid"><Meta label="Agent ID" value={selected.id}/><Meta label="Version" value={`v${selected.version}`}/><Meta label="Runtime" value={selected.runtime}/><Meta label="Owner team" value={titleCase(selected.owner)}/></div>
            <div className="agent-stats"><div><Clock3 size={16}/><strong>{selected.settings.timeout_seconds}s</strong><small>Timeout</small></div><div><RefreshCw size={16}/><strong>{selected.settings.max_retries}</strong><small>Max retries</small></div><div><GitBranch size={16}/><strong>{selected.repositories.length}</strong><small>Repositories</small></div><div><ShieldCheck size={16}/><strong>{selected.knowledge.length}</strong><small>Knowledge scopes</small></div></div>
          </div>
          <div className="agent-resource-grid">
            <TagCard title="Capabilities" values={selected.capabilities}/><TagCard title="Repositories" values={selected.repositories}/><TagCard title="Knowledge scopes" values={selected.knowledge}/><TagCard title="Tags" values={selected.tags}/>
          </div>
          <div className="panel manifest-panel"><div className="panel-heading"><div><h2>Runtime declaration</h2><p>Manifest entrypoint reference</p></div></div><code>{selected.entrypoint}</code></div>
        </> : <div className="panel empty-state">{loading ? 'Loading agent details…' : 'Select an agent to inspect its manifest.'}</div>}
      </section>
    </div>
    <div className="info-note"><ShieldCheck size={16}/><span>Agent metadata is loaded from one <code>agents/&lt;agent-id&gt;/agent.json</code> manifest per agent. The entrypoint is metadata only; this increment does not import or execute agent code.</span></div>
  </div>;
}

function Meta({ label, value }: { label: string; value: string }) {
  return <div className="agent-meta"><small>{label}</small><strong>{value}</strong></div>;
}

function TagCard({ title, values }: { title: string; values: string[] }) {
  return <div className="panel resource-card"><div className="resource-heading"><h3>{title}</h3><span>{values.length}</span></div>{values.length ? <div className="tag-list">{values.map(value => <span className="resource-tag" key={value}>{titleCase(value)}</span>)}</div> : <p className="muted">None declared</p>}</div>;
}
