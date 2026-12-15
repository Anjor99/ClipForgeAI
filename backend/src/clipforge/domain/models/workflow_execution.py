import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column

from clipforge.infrastructure.database.base import Base


class WorkflowExecution(Base):
    __tablename__ = "workflow_executions"

    __table_args__ = (
        CheckConstraint(
            "status IN ('pending','running','paused','completed','failed','cancelled')",
            name="ck_workflow_executions_status",
        ),
        CheckConstraint(
            "attempt_number > 0",
            name="ck_workflow_executions_attempt_positive",
        ),
        CheckConstraint(
            "completed_at IS NULL OR started_at IS NULL OR completed_at >= started_at",
            name="ck_workflow_executions_time_order",
        ),
        CheckConstraint(
            "pause_reason IS NULL OR pause_reason IN "
            "('human_review','user_requested','system','recovery_required')",
            name="ck_workflow_executions_pause_reason",
        ),
        Index(
            "uq_workflow_executions_job_attempt",
            "job_id",
            "attempt_number",
            unique=True,
        ),
        Index("ix_workflow_executions_job_status", "job_id", "status"),
        Index("ix_workflow_executions_status_started_at", "status", "started_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    job_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("production_jobs.id", ondelete="RESTRICT"),
        nullable=False,
    )
    status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)
    current_node: Mapped[str | None] = mapped_column(String(100), nullable=True)
    pause_reason: Mapped[str | None] = mapped_column(String(30), nullable=True)
    attempt_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )