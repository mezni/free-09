import { useEffect, useState } from 'react';
import { AlertCircle, BookOpen, FileText, RefreshCw, ShieldCheck, Users, Bot } from 'lucide-react';
import { knowledgeApi, type KnowledgeDomain } from '../../shared/api';

const titleCase = (value: string) => value.replaceAll('-', ' ').replace(/\b\w/g, c => c.toUpperCase());

export function KnowledgePage() {
  const [items, setItems] = useState<KnowledgeDomain[]>([]);
  const [selected, setSelected] = useState<KnowledgeDomain | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  async function load() {
    setLoading(true); setError('');
    try { const result = await knowledgeApi.list(); setItems(result); setSelected(current => result.find(x => x.id === current?.id) ?? result[0] ?? null); }
    catch (err) { setError(err instanceof Error ? err.message : 'Unable to load knowledge domains'); }
    finally { setLoading(false); }
  }
  useEffect(() => { void load(); }, []);
  return <div className="page-content">
    <div className="page-heading"><div><div className="eyebrow">KNOWLEDGE REGISTRY</div><h1>Knowledge</h1><p>Manage shared knowledge domains and inspect their declared sources and consumers.</p></div><button className="button secondary" onClick={() => void load()}><RefreshCw size={15}/> Refresh</button></div>
    {error && <div className="error-banner"><AlertCircle size={17}/>{error}<span>Check that the API is running.</span></div>}
    <div className="agent-layout">
      <section className="panel agent-list-panel"><div className="panel-heading"><div><h2>Knowledge domains</h2><p>{items.length} manifests discovered</p></div><span className="count-pill">{items.length}</span></div>
        {loading && items.length === 0 ? <div className="empty-state">Loading knowledge…</div> : items.map(item => <button key={item.id} className={`agent-list-item ${selected?.id === item.id ? 'active' : ''}`} onClick={() => setSelected(item)}><span className="agent-avatar"><BookOpen size={17}/></span><span className="agent-list-copy"><strong>{item.name}</strong><small>{item.id} · v{item.version}</small></span><span className={`agent-status ${item.status === 'active' ? 'published' : 'archived'}`}>{item.status}</span></button>)}
        {!loading && items.length === 0 && <div className="empty-state">No knowledge manifests found in the knowledge directory.</div>}
      </section>
      <section className="agent-detail-column">{selected ? <><div className="panel agent-overview"><div className="detail-title"><div><div className="eyebrow">KNOWLEDGE MANIFEST</div><h2>{selected.name}</h2><p>{selected.description}</p></div><span className={`agent-status ${selected.status === 'active' ? 'published' : 'archived'}`}>{selected.status}</span></div>
        <div className="agent-meta-grid"><Meta label="Knowledge ID" value={selected.id}/><Meta label="Version" value={`v${selected.version}`}/><Meta label="Visibility" value={titleCase(selected.visibility)}/><Meta label="Formats" value={selected.settings.supported_formats.join(', ').toUpperCase()}/></div>
        <div className="agent-stats"><div><FileText size={16}/><strong>{selected.document_count}</strong><small>Documents found</small></div><div><Users size={16}/><strong>{selected.teams.length}</strong><small>Teams assigned</small></div><div><Bot size={16}/><strong>{selected.agents.length}</strong><small>Agents declaring</small></div><div><ShieldCheck size={16}/><strong>{selected.sources.length}</strong><small>Sources</small></div></div></div>
        <div className="agent-resource-grid"><TagCard title="Authorized teams (configured)" values={selected.teams}/><TagCard title="Agent declarations" values={selected.agents}/></div>
        <div className="panel manifest-panel"><div className="panel-heading"><div><h2>Knowledge sources</h2><p>Filesystem paths declared by this manifest</p></div></div>{selected.sources.map(source => <div className="knowledge-source" key={source.id}><div><strong>{titleCase(source.id)}</strong><small>{source.type}</small></div><code>{`knowledge/${selected.id}/${source.path}`}</code></div>)}<div className="knowledge-settings"><span>Chunk size <strong>{selected.settings.chunk_size}</strong></span><span>Overlap <strong>{selected.settings.chunk_overlap}</strong></span></div></div>
      </> : <div className="panel empty-state">{loading ? 'Loading knowledge details…' : 'Select a knowledge domain to inspect its manifest.'}</div>}</section>
    </div>
    <div className="info-note"><ShieldCheck size={16}/><span>Knowledge manifests declare metadata and source locations only. Document ingestion, embeddings and retrieval are not implemented yet. Team assignments are displayed as configuration metadata, not runtime authorization enforcement.</span></div>
  </div>;
}
function Meta({ label, value }: { label: string; value: string }) { return <div className="agent-meta"><small>{label}</small><strong>{value}</strong></div>; }
function TagCard({ title, values }: { title: string; values: string[] }) { return <div className="panel resource-card"><div className="resource-heading"><h3>{title}</h3><span>{values.length}</span></div>{values.length ? <div className="tag-list">{values.map(value => <span className="resource-tag" key={value}>{titleCase(value)}</span>)}</div> : <p className="muted">None configured</p>}</div>; }
