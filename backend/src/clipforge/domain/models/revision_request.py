import uuid
from datetime import datetime
from sqlalchemy import *
from sqlalchemy.orm import Mapped, mapped_column
from clipforge.infrastructure.database.base import Base

class RevisionRequest(Base):
    __tablename__ = "revision_requests"
    __table_args__ = (
        CheckConstraint("target_component IN ('script','scene','audio','visual','captions','render','full_video')", name="ck_revision_requests_target_component"),
        CheckConstraint("status IN ('pending','in_progress','completed','cancelled')", name="ck_revision_requests_status"),
        Index("ix_revision_requests_job_status", "job_id", "status"),
        Index("ix_revision_requests_target_render", "target_render_id"),
        Index("ix_revision_requests_review", "review_id"),
    )
    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("production_jobs.id", ondelete="RESTRICT"), nullable=False)
    target_render_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("video_renders.id", ondelete="RESTRICT"), nullable=False)
    review_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("human_reviews.id", ondelete="RESTRICT"), nullable=False)
    target_component: Mapped[str] = mapped_column(String(30), nullable=False)
    instruction: Mapped[str] = mapped_column(Text, nullable=False)
    affected_components: Mapped[dict | list] = mapped_column(JSON, default=list, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
