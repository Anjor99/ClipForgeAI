import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from clipforge.infrastructure.database.base import Base


class ProductionJob(Base):
    __tablename__ = "production_jobs"

    __table_args__ = (
        CheckConstraint(
            "status IN ('draft','queued','in_progress','awaiting_review',"
            "'revision_requested','approved','exporting','completed',"
            "'rejected','failed','cancelled')",
            name="ck_production_jobs_status",
        ),
        CheckConstraint(
            "target_duration_seconds > 0",
            name="ck_production_jobs_duration_positive",
        ),
        CheckConstraint(
            "length(trim(title)) > 0",
            name="ck_production_jobs_title_not_empty",
        ),
        Index("ix_production_jobs_project_status", "project_id", "status"),
        Index("ix_production_jobs_project_created_at", "project_id", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("projects.id", ondelete="RESTRICT"),
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    topic: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="draft", nullable=False)
    target_duration_seconds: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )