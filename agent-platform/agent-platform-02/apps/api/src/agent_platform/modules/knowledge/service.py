import json

from agent_platform.modules.knowledge.repository import KnowledgeRegistryRepository
from agent_platform.modules.knowledge.schemas import KnowledgeSummary
from agent_platform.modules.teams.repository import TeamsConfigRepository


class KnowledgeRegistryService:
    def __init__(
        self,
        repository: KnowledgeRegistryRepository,
        teams_repository: TeamsConfigRepository,
        agents_dir,
    ):
        self.repository = repository
        self.teams_repository = teams_repository
        self.agents_dir = agents_dir

    def list_knowledge(self) -> list[KnowledgeSummary]:
        return [self._summary(manifest) for manifest in self.repository.list_manifests()]

    def get_knowledge(self, knowledge_id: str) -> KnowledgeSummary | None:
        return next((item for item in self.list_knowledge() if item.id == knowledge_id), None)

    def _summary(self, manifest) -> KnowledgeSummary:
        config = self.teams_repository.load()
        teams = sorted(
            team_id for team_id, team in config.teams.items() if manifest.id in team.knowledge
        )
        agents = []
        for agent_file in sorted(self.agents_dir.glob("*/agent.json")):
            payload = json.loads(agent_file.read_text(encoding="utf-8"))
            if manifest.id in payload.get("knowledge", []):
                agents.append(payload.get("id", agent_file.parent.name))
        documents = set()
        domain_dir = self.repository.knowledge_dir / manifest.id
        for source in manifest.sources:
            source_dir = (domain_dir / source.path).resolve()
            if source_dir.exists() and source_dir.is_dir():
                for path in source_dir.rglob("*"):
                    if (
                        path.is_file()
                        and path.suffix.lower().lstrip(".") in manifest.settings.supported_formats
                    ):
                        documents.add(path.relative_to(domain_dir).as_posix())
        return KnowledgeSummary(
            **manifest.model_dump(),
            teams=teams,
            agents=sorted(agents),
            document_count=len(documents),
        )
