import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "execution_records",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("agent_name", sa.String(length=128), nullable=False),
        sa.Column("agent_version", sa.String(length=64), nullable=False),
        sa.Column("requested_by", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("input_payload", sa.JSON(), nullable=False),
        sa.Column("result", sa.JSON(), nullable=True),
        sa.Column("error_message", sa.String(), nullable=True),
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
    )

    op.create_index(
        "ix_execution_records_agent_name",
        "execution_records",
        ["agent_name"],
    )
    op.create_index(
        "ix_execution_records_status",
        "execution_records",
        ["status"],
    )
    op.create_index(
        "ix_execution_records_created_at",
        "execution_records",
        ["created_at"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_execution_records_created_at",
        table_name="execution_records",
    )
    op.drop_index(
        "ix_execution_records_status",
        table_name="execution_records",
    )
    op.drop_index(
        "ix_execution_records_agent_name",
        table_name="execution_records",
    )
    op.drop_table("execution_records")
