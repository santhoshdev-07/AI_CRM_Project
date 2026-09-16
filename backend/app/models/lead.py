from datetime import datetime
from enum import Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from sqlalchemy import DateTime, Enum as SqlEnum, Float, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class LeadStage(str, Enum):
    NEW = "NEW"
    QUALIFIED = "QUALIFIED"
    PROPOSAL = "PROPOSAL"
    WON = "WON"
    LOST = "LOST"


class LeadPriority(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class Lead(Base):
    __tablename__ = "leads"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    company_name: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    email: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
        unique=True,
        index=True,
    )

    phone: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    job_title: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    industry: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    source: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    stage: Mapped[LeadStage] = mapped_column(
        SqlEnum(LeadStage),
        default=LeadStage.NEW,
        nullable=False,
    )

    priority: Mapped[LeadPriority] = mapped_column(
        SqlEnum(LeadPriority),
        default=LeadPriority.MEDIUM,
        nullable=False,
    )

    deal_value: Mapped[float] = mapped_column(
        Float,
        default=0,
        nullable=False,
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )
    follow_ups = relationship(
        "FollowUp",
        back_populates="lead",
        cascade="all, delete-orphan",
    )
    