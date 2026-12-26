from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import JSON, DateTime, Index, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from agent_platform.infrastructure.persistence.database import Base


class ExecutionModel(Base):
    __tablename__ = "execution_records"

    __table_args__ = (
        Index("ix_execution_records_agent_name", "agent_name"),
        Index("ix_execution_records_status", "status"),
        Index("ix_execution_records_created_at", "created_at"),
    )

    id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )

    agent_name: Mapped[str] = mapped_column(
        String(128),
        nullable=False,
    )

    agent_version: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
    )

    requested_by: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
    )

    input_payload: Mapped[dict[str, Any]] = mapped_column(
        JSON,
        nullable=False,
    )

    result: Mapped[dict[str, Any] | None] = mapped_column(
        JSON,
        nullable=True,
    )

    error_message: Mapped[str | None] = mapped_column(
        String,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
