from uuid import UUID


class ExecutionDispatchError(Exception):
    def __init__(
        self,
        execution_id: UUID,
        message: str = "Execution was persisted but could not be dispatched",
    ) -> None:
        self.execution_id = execution_id
        super().__init__(message)
