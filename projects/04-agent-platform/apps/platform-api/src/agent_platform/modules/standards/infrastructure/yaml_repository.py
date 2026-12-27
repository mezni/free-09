from pathlib import Path

import yaml

from agent_platform.modules.standards.domain.models import (
    StandardRule,
    StandardsDocument,
)


class YamlStandardsRepository:
    def __init__(self, standards_path: Path) -> None:
        self._standards_path = standards_path

    def load(self) -> StandardsDocument:
        if not self._standards_path.is_file():
            raise FileNotFoundError(f"Standards file not found: {self._standards_path}")

        payload = yaml.safe_load(self._standards_path.read_text(encoding="utf-8")) or {}
        rules = tuple(
            StandardRule(
                id=item["id"],
                description=item.get("description", ""),
                severity=item.get("severity", "low"),
                mandatory=bool(item.get("mandatory", False)),
                enabled=bool(item.get("enabled", True)),
            )
            for item in payload.get("rules", [])
        )

        disabled_mandatory = [rule.id for rule in rules if rule.mandatory and not rule.enabled]
        if disabled_mandatory:
            raise ValueError(
                "Mandatory standards cannot be disabled: " + ", ".join(disabled_mandatory)
            )

        return StandardsDocument(
            version=str(payload.get("version", "unknown")),
            rules=rules,
        )
