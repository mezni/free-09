"""Create agents table and enforce tenant isolation.

Revision ID: 0001_agents_rls
Revises:
"""

import sqlalchemy as sa
from alembic import op

revision = "0001_agents_rls"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "agents",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("tenant_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("owner_id", sa.String(length=255), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("description", sa.Text(), nullable=False, server_default=""),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
        sa.PrimaryKeyConstraint("id", name="pk_agents"),
        sa.CheckConstraint(
            "length(btrim(name)) BETWEEN 1 AND 100",
            name="ck_agents_name_not_blank",
        ),
        sa.CheckConstraint(
            "status IN ('draft', 'published', 'archived')",
            name="ck_agents_status",
        ),
    )
    op.create_index("ix_agents_tenant_id", "agents", ["tenant_id"])
    op.create_index(
        "ix_agents_tenant_created",
        "agents",
        ["tenant_id", "created_at", "id"],
    )

    op.execute("ALTER TABLE agents ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE agents FORCE ROW LEVEL SECURITY")

    op.execute(
        """
        CREATE POLICY agents_tenant_isolation
        ON agents
        USING (
            tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid
        )
        WITH CHECK (
            tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid
        )
        """
    )

    # The application role is provisioned by the environment/bootstrap process.
    # Fail migration if it is missing; do not silently grant owner/superuser access.
    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'agent_platform_app') THEN
                RAISE EXCEPTION
                    'Required role agent_platform_app is missing. Provision a restricted '
                    'runtime role before running migrations.';
            END IF;
        END
        $$;
        """
    )
    op.execute("GRANT USAGE ON SCHEMA public TO agent_platform_app")
    op.execute("GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE agents TO agent_platform_app")


def downgrade() -> None:
    op.execute("DROP POLICY IF EXISTS agents_tenant_isolation ON agents")
    op.drop_index("ix_agents_tenant_created", table_name="agents")
    op.drop_index("ix_agents_tenant_id", table_name="agents")
    op.drop_table("agents")
