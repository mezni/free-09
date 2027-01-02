import enum

from sqlalchemy import JSON, Enum, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from api.core.database import Base


class PolicyDecision(str, enum.Enum):
    ALLOW = "allow"
    APPROVAL = "approval"
    DENY = "deny"


class Policy(Base):
    __tablename__ = "policies"

    id: Mapped[int] = mapped_column(primary_key=True)
    team_id: Mapped[int] = mapped_column(index=True)
    agent_id: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
        index=True,
    )

    name: Mapped[str] = mapped_column(String(100))
    rules: Mapped[list] = mapped_column(JSON)
