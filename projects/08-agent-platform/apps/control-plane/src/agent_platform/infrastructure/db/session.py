from collections.abc import Iterator
from contextlib import contextmanager
from uuid import UUID

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from agent_platform.config import get_settings


def build_engine(database_url: str | None = None) -> Engine:
    url = database_url or get_settings().database_url
    return create_engine(url, pool_pre_ping=True)


def build_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


@contextmanager
def tenant_transaction(
    session_factory: sessionmaker[Session],
    tenant_id: UUID,
) -> Iterator[Session]:
    """Open a transaction and set a transaction-local RLS tenant context.

    `tenant_id` must have been resolved by trusted server-side authentication code.
    The `true` argument to set_config makes the setting local to the current transaction,
    preventing tenant context from leaking when a pooled connection is reused.
    """
    with session_factory() as session, session.begin():
        session.execute(
            text("SELECT set_config('app.tenant_id', :tenant_id, true)"),
            {"tenant_id": str(tenant_id)},
        )
        yield session
