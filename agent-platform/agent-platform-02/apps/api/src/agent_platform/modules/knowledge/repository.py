import json
from pathlib import Path

from pydantic import ValidationError

from agent_platform.modules.knowledge.schemas import KnowledgeManifest


class KnowledgeRegistryRepository:
    def __init__(self, knowledge_dir: Path):
        self.knowledge_dir = knowledge_dir

    def list_manifests(self) -> list[KnowledgeManifest]:
        if not self.knowledge_dir.exists():
            return []
        manifests: list[KnowledgeManifest] = []
        seen: set[str] = set()
        for manifest_path in sorted(self.knowledge_dir.glob("*/knowledge.json")):
            try:
                payload = json.loads(manifest_path.read_text(encoding="utf-8"))
                manifest = KnowledgeManifest.model_validate(payload)
            except (OSError, json.JSONDecodeError, ValidationError) as exc:
                raise ValueError(f"Invalid knowledge manifest '{manifest_path}': {exc}") from exc
            if manifest.id != manifest_path.parent.name:
                raise ValueError(
                    f"Knowledge id '{manifest.id}' must match directory '{manifest_path.parent.name}'"
                )
            if manifest.id in seen:
                raise ValueError(f"Duplicate knowledge id '{manifest.id}'")
            seen.add(manifest.id)
            for source in manifest.sources:
                resolved = (manifest_path.parent / source.path).resolve()
                if not resolved.is_relative_to(manifest_path.parent.resolve()):
                    raise ValueError(f"Source '{source.id}' escapes knowledge directory")
            manifests.append(manifest)
        return manifests
