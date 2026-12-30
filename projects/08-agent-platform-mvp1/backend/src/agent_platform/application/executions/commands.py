from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class CreateExecutionCommand:
    agent_id: UUID
    agent_version_id: UUID
    task: str

    def __post_init__(self) -> None:
        normalized_task = self.task.strip()

        if not normalized_task:
            raise ValueError("Execution task cannot be empty.")

        if len(normalized_task) > 10_000:
            raise ValueError("Execution task cannot exceed 10000 characters.")

        object.__setattr__(self, "task", normalized_task)
