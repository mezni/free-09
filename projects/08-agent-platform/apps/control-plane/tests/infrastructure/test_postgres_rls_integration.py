import os
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.exc import DBAPIError

DATABASE_URL = os.getenv("TEST_DATABASE_URL")


@pytest.mark.skipif(not DATABASE_URL, reason="TEST_DATABASE_URL is not configured")
def test_postgres_rls_isolates_tenants() -> None:
    """Requires a disposable database already migrated with the runtime role."""
    assert DATABASE_URL is not None
    engine = create_engine(DATABASE_URL)
    tenant_a = uuid4()
    tenant_b = uuid4()
    agent_id = uuid4()

    try:
        with engine.begin() as connection:
            connection.execute(
                text("SELECT set_config('app.tenant_id', :tenant, true)"),
                {"tenant": str(tenant_a)},
            )
            connection.execute(
                text(
                    """
                    INSERT INTO agents
                    (id, tenant_id, owner_id, name, description, status)
                    VALUES (:id, :tenant, 'owner-a', 'Agent A', '', 'draft')
                    """
                ),
                {"id": str(agent_id), "tenant": str(tenant_a)},
            )

        with engine.begin() as connection:
            connection.execute(
                text("SELECT set_config('app.tenant_id', :tenant, true)"),
                {"tenant": str(tenant_b)},
            )
            visible = connection.execute(
                text("SELECT id FROM agents WHERE id = :id"),
                {"id": str(agent_id)},
            ).first()
            assert visible is None

            with pytest.raises(DBAPIError):
                connection.execute(
                    text(
                        """
                        INSERT INTO agents
                        (id, tenant_id, owner_id, name, description, status)
                        VALUES (:id, :tenant, 'owner-b', 'Cross Tenant', '', 'draft')
                        """
                    ),
                    {"id": str(uuid4()), "tenant": str(tenant_a)},
                )
    finally:
        # Cleanup must use a privileged test-only connection in real CI. This test
        # deliberately leaves cleanup to disposable database recreation rather than
        # granting BYPASSRLS or owner access to the application role.
        engine.dispose()
