import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from clipforge.infrastructure.database.base import Base


class AgentTask(Base):
    __tablename__ = "agent_tasks"

    __table_args__ = (
        CheckConstraint(
            "status IN ('pending','running','completed','failed','skipped','cancelled')",
            name="ck_agent_tasks_status",
        ),
        CheckConstraint(
            "attempt_count >= 0",
            name="ck_agent_tasks_attempt_count",
        ),
        CheckConstraint(
            "max_attempts > 0",
            name="ck_agent_tasks_max_attempts",
        ),
        CheckConstraint(
            "error_category IS NULL OR error_category IN "
            "('transient','configuration','input','resource','permanent')",
            name="ck_agent_tasks_error_category",
        ),
        Index(
            "uq_agent_tasks_execution_task_key",
            "execution_id",
            "task_key",
            unique=True,
        ),
        Index("ix_agent_tasks_execution_status", "execution_id", "status"),
        Index("ix_agent_tasks_agent_created_at", "agent_name", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    execution_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("workflow_executions.id", ondelete="RESTRICT"),
        nullable=False,
    )
    agent_name: Mapped[str] = mapped_column(String(100), nullable=False)
    task_type: Mapped[str] = mapped_column(String(100), nullable=False)
    task_key: Mapped[str] = mapped_column(String(150), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)

    attempt_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    max_attempts: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    next_retry_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    input_data: Mapped[dict | list | None] = mapped_column(JSON, nullable=True)
    output_data: Mapped[dict | list | None] = mapped_column(JSON, nullable=True)

    error_code: Mapped[str | None] = mapped_column(String(100), nullable=True)
    error_category: Mapped[str | None] = mapped_column(String(30), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )