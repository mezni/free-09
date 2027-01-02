import { useEffect, useState } from 'react';
import { AlertCircle, BookOpen, Bot, GitBranch, Users, RefreshCw, ShieldCheck } from 'lucide-react';
import { teamsApi, type Team, type TeamDetail } from '../../shared/api';
const titleCase = (value: string) => value.replaceAll('-', ' ').replace(/\b\w/g, c => c.toUpperCase());
export function TeamsPage() {
  const [teams, setTeams] = useState<Team[]>([]);
  const [selected, setSelected] = useState<TeamDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  async function load(teamId?: string) {
    setLoading(true); setError('');
    try { const items = await teamsApi.list(); setTeams(items); const next = teamId ?? selected?.id ?? items[0]?.id; setSelected(next ? await teamsApi.get(next) : null); }
    catch (err) { setError(err instanceof Error ? err.message : 'Unable to load teams'); }
    finally { setLoading(false); }
  }
  useEffect(() => { void load(); }, []);
  return <div className="page-content">
    <div className="page-heading"><div><div className="eyebrow">ORGANIZATION</div><h1>Teams</h1><p>Manage team membership and the resources available to each team.</p></div><button className="button secondary" onClick={() => void load()}><RefreshCw size={15}/> Refresh</button></div>
    {error && <div className="error-banner"><AlertCircle size={17}/>{error}<span>Check that the API is running.</span></div>}
    <div className="team-layout"><section className="panel team-list-panel"><div className="panel-heading"><div><h2>Team directory</h2><p>{teams.length} teams configured</p></div><span className="count-pill">{teams.length}</span></div>
      {loading && teams.length === 0 ? <div className="empty-state">Loading teams…</div> : teams.map(team => <button key={team.id} className={`team-list-item ${selected?.id === team.id ? 'active' : ''}`} onClick={() => void load(team.id)}><span className="team-avatar">{team.id.slice(0,2).toUpperCase()}</span><span className="team-list-copy"><strong>{titleCase(team.id)}</strong><small>{team.members_count} members · {team.repos.length} repositories</small></span><span className="team-arrow">›</span></button>)}
      {!loading && teams.length === 0 && <div className="empty-state">No teams configured.</div>}
    </section>
    <section className="team-detail-column">{selected ? <><div className="panel team-overview"><div className="detail-title"><div><div className="eyebrow">TEAM DETAILS</div><h2>{titleCase(selected.id)}</h2><p>Team resource scope and membership</p></div><span className="status-chip"><span/> Active</span></div><div className="metric-row"><div className="mini-metric"><Users size={17}/><strong>{selected.members_count}</strong><small>Members</small></div><div className="mini-metric"><GitBranch size={17}/><strong>{selected.repos.length}</strong><small>Repositories</small></div><div className="mini-metric"><Bot size={17}/><strong>{selected.agents.length}</strong><small>Agents</small></div><div className="mini-metric"><BookOpen size={17}/><strong>{selected.knowledge.length}</strong><small>Knowledge bases</small></div></div></div>
      <div className="panel"><div className="panel-heading"><div><h2>Team members</h2><p>Users assigned to this team</p></div><span className="count-pill">{selected.members.length}</span></div><div className="member-table"><div className="table-head"><span>USER</span><span>ROLE</span></div>{selected.members.map(member => <div className="member-row" key={member.username}><div className="member-identity"><span className="person-avatar">{member.username.slice(0,1).toUpperCase()}</span><strong>{member.username}</strong></div><span className={`role-tag ${member.role}`}>{member.role}</span></div>)}</div></div>
      <div className="resource-grid"><ResourceCard icon={<GitBranch size={17}/>} title="Repositories" values={selected.repos}/><ResourceCard icon={<Bot size={17}/>} title="Available agents" values={selected.agents}/><ResourceCard icon={<BookOpen size={17}/>} title="Knowledge" values={selected.knowledge}/></div></> : <div className="panel empty-state">{loading ? 'Loading team details…' : 'Select a team to view details.'}</div>}</section></div>
    <div className="info-note"><ShieldCheck size={16}/><span>Team configuration is currently read-only and loaded from <code>config/teams.json</code>. Authentication and write operations will be introduced in a later step.</span></div>
  </div>;
}
function ResourceCard({icon,title,values}:{icon:React.ReactNode;title:string;values:string[]}) { return <div className="panel resource-card"><div className="resource-heading">{icon}<h3>{title}</h3><span>{values.length}</span></div>{values.length ? <div className="tag-list">{values.map(value=><span className="resource-tag" key={value}>{value}</span>)}</div> : <p className="muted">No resources assigned</p>}</div>; }
