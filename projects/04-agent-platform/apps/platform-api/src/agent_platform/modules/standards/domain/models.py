from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class StandardRule:
    id: str
    description: str
    severity: str
    mandatory: bool
    enabled: bool


@dataclass(frozen=True, slots=True)
class StandardsDocument:
    version: str
    rules: tuple[StandardRule, ...]
