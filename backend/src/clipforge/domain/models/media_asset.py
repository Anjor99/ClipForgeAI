import uuid
from datetime import datetime
from sqlalchemy import *
from sqlalchemy.orm import Mapped, mapped_column
from clipforge.infrastructure.database.base import Base

class MediaAsset(Base):
    __tablename__ = "media_assets"
    __table_args__ = (
        CheckConstraint("asset_type IN ('image','video','audio','subtitle','other')", name="ck_media_assets_type"),
        CheckConstraint("source_type IN ('stock','generated','uploaded','recorded')", name="ck_media_assets_source"),
        CheckConstraint("status IN ('available','processing','missing','failed','deleted')", name="ck_media_assets_status"),
        Index("ix_media_assets_job_type", "job_id", "asset_type"),
        Index("ix_media_assets_job_status", "job_id", "status"),
    )
    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("production_jobs.id", ondelete="RESTRICT"), nullable=False)
    asset_type: Mapped[str] = mapped_column(String(20), nullable=False)
    source_type: Mapped[str] = mapped_column(String(20), nullable=False)
    file_path: Mapped[str] = mapped_column(Text, nullable=False)
    provider: Mapped[str | None] = mapped_column(String(100), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="available", nullable=False)
    checksum: Mapped[str | None] = mapped_column(String(128), nullable=True)
    metadata_json: Mapped[dict | list | None] = mapped_column("metadata", JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
