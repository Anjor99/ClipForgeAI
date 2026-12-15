import uuid
from datetime import datetime
from sqlalchemy import *
from sqlalchemy.orm import Mapped, mapped_column
from clipforge.infrastructure.database.base import Base

class VideoRender(Base):
    __tablename__ = "video_renders"
    __table_args__ = (
        CheckConstraint("version > 0", name="ck_video_renders_version_positive"),
        CheckConstraint("status IN ('queued','rendering','completed','failed')", name="ck_video_renders_status"),
        CheckConstraint("duration_seconds IS NULL OR duration_seconds > 0", name="ck_video_renders_duration_positive"),
        Index("uq_video_renders_job_version", "job_id", "version", unique=True),
        Index("ix_video_renders_job_status", "job_id", "status"),
        Index("ix_video_renders_job_created_at", "job_id", "created_at"),
    )
    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("production_jobs.id", ondelete="RESTRICT"), nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    file_path: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="queued", nullable=False)
    duration_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    resolution: Mapped[str | None] = mapped_column(String(20), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
