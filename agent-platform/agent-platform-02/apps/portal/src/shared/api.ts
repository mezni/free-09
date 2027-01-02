export type Team = { id: string; members_count: number; repos: string[]; agents: string[]; knowledge: string[] };
export type TeamDetail = Team & { members: { username: string; role: string }[] };
const API_BASE = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000/api/v1';
async function request<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`);
  if (!response.ok) throw new Error(`API request failed (${response.status})`);
  return response.json() as Promise<T>;
}
export const teamsApi = { list: () => request<Team[]>('/teams'), get: (id: string) => request<TeamDetail>(`/teams/${encodeURIComponent(id)}`) };

export type Agent = {
  id: string;
  name: string;
  description: string;
  version: string;
  status: 'draft' | 'published' | 'deprecated' | 'archived';
  runtime: string;
  entrypoint: string;
  owner: string;
  capabilities: string[];
  repositories: string[];
  knowledge: string[];
  tags: string[];
  settings: { timeout_seconds: number; max_retries: number };
};
export const agentsApi = {
  list: () => request<Agent[]>('/agents'),
  get: (id: string) => request<Agent>(`/agents/${encodeURIComponent(id)}`),
};

export type KnowledgeSource = { id: string; type: 'filesystem'; path: string };
export type KnowledgeDomain = {
  id: string; name: string; description: string; version: string; status: 'active' | 'disabled';
  visibility: 'team_scoped'; sources: KnowledgeSource[];
  settings: { supported_formats: string[]; chunk_size: number; chunk_overlap: number };
  teams: string[]; agents: string[]; document_count: number;
};
export const knowledgeApi = {
  list: () => request<KnowledgeDomain[]>('/knowledge'),
  get: (id: string) => request<KnowledgeDomain>(`/knowledge/${encodeURIComponent(id)}`),
};
