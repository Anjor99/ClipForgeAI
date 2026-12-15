import uuid
from datetime import datetime
from sqlalchemy import *
from sqlalchemy.orm import Mapped, mapped_column
from clipforge.infrastructure.database.base import Base

class JobPublishTarget(Base):
    __tablename__ = "job_publish_targets"
    __table_args__ = (
        CheckConstraint("status IN ('pending','scheduled','published','failed','cancelled')", name="ck_job_publish_targets_status"),
        Index("uq_job_publish_targets_job_account", "job_id", "platform_account_id", unique=True),
        Index("ix_job_publish_targets_account_status", "platform_account_id", "status"),
        Index("ix_job_publish_targets_job_status", "job_id", "status"),
    )
    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("production_jobs.id", ondelete="RESTRICT"), nullable=False)
    platform_account_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("platform_accounts.id", ondelete="RESTRICT"), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
