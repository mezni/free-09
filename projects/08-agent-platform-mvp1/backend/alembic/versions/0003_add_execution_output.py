"""Add output to executions.

Revision ID: 0003_add_execution_output
Revises: 0002_add_execution_task
"""

import sqlalchemy as sa

from alembic import op

revision = "0003_add_execution_output"
down_revision = "0002_add_execution_task"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "executions",
        sa.Column("output", sa.Text(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("executions", "output")