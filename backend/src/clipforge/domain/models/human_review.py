import uuid
from datetime import datetime
from sqlalchemy import *
from sqlalchemy.orm import Mapped, mapped_column
from clipforge.infrastructure.database.base import Base

class HumanReview(Base):
    __tablename__ = "human_reviews"
    __table_args__ = (
        CheckConstraint("decision IN ('approved','rejected','revision_requested')", name="ck_human_reviews_decision"),
        Index("ix_human_reviews_job_reviewed_at", "job_id", "reviewed_at"),
        Index("ix_human_reviews_render_reviewed_at", "render_id", "reviewed_at"),
        Index("ix_human_reviews_user_reviewed_at", "user_id", "reviewed_at"),
    )
    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("production_jobs.id", ondelete="RESTRICT"), nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    render_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("video_renders.id", ondelete="RESTRICT"), nullable=False)
    decision: Mapped[str] = mapped_column(String(30), nullable=False)
    feedback: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
