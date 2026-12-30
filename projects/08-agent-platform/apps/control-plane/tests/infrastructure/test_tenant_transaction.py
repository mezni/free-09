from collections.abc import Iterator
from contextlib import contextmanager
from uuid import uuid4

from agent_platform.infrastructure.db.session import tenant_transaction


class FakeSession:
    def __init__(self) -> None:
        self.executed: list[tuple[str, dict[str, str]]] = []

    def execute(self, statement: object, parameters: dict[str, str]) -> None:
        self.executed.append((str(statement), parameters))


class FakeSessionContext:
    def __init__(self, session: FakeSession) -> None:
        self.session = session

    def __enter__(self) -> FakeSession:
        return self.session

    def __exit__(self, *args: object) -> None:
        return None

    @contextmanager
    def begin(self) -> Iterator[None]:
        yield


def test_tenant_transaction_sets_transaction_local_tenant_context() -> None:
    tenant_id = uuid4()
    session = FakeSession()

    class Factory:
        def __call__(self) -> FakeSessionContext:
            return FakeSessionContext(session)

    with tenant_transaction(Factory(), tenant_id):  # type: ignore[arg-type]
        pass

    statement, parameters = session.executed[0]
    assert "set_config('app.tenant_id'" in statement
    assert parameters == {"tenant_id": str(tenant_id)}
