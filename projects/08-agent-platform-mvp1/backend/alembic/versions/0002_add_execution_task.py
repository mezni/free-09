"""Add task to executions.

Revision ID: 0002_add_execution_task
Revises: 0001_create_executions
"""

import sqlalchemy as sa

from alembic import op

revision = "0002_add_execution_task"
down_revision = "0001_create_executions"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "executions",
        sa.Column(
            "task",
            sa.String(length=10000),
            nullable=False,
            server_default="Legacy execution without task",
        ),
    )

    op.alter_column(
        "executions",
        "task",
        server_default=None,
    )


def downgrade() -> None:
    op.drop_column("executions", "task")
