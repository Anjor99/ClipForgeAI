import uuid
from datetime import datetime
from sqlalchemy import *
from sqlalchemy.orm import Mapped, mapped_column
from clipforge.infrastructure.database.base import Base

class QualityReport(Base):
    __tablename__ = "quality_reports"
    __table_args__ = (
        CheckConstraint("version > 0", name="ck_quality_reports_version_positive"),
        CheckConstraint("result IN ('passed','failed','needs_revision')", name="ck_quality_reports_result"),
        CheckConstraint("quality_score IS NULL OR (quality_score >= 0 AND quality_score <= 100)", name="ck_quality_reports_score_range"),
        Index("uq_quality_reports_render_version", "render_id", "version", unique=True),
        Index("ix_quality_reports_render_result", "render_id", "result"),
    )
    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    render_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("video_renders.id", ondelete="RESTRICT"), nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    result: Mapped[str] = mapped_column(String(20), nullable=False)
    quality_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    findings: Mapped[dict | list] = mapped_column(JSON, default=list, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
