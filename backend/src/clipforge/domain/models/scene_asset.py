import uuid
from datetime import datetime
from sqlalchemy import *
from sqlalchemy.orm import Mapped, mapped_column
from clipforge.infrastructure.database.base import Base

class SceneAsset(Base):
    __tablename__ = "scene_assets"
    __table_args__ = (
        CheckConstraint("sequence_order >= 0", name="ck_scene_assets_sequence_nonnegative"),
        CheckConstraint("usage_type IN ('background','overlay','foreground','transition','audio')", name="ck_scene_assets_usage_type"),
        Index("uq_scene_assets_scene_sequence", "scene_id", "sequence_order", unique=True),
        Index("uq_scene_assets_scene_asset_usage", "scene_id", "asset_id", "usage_type", unique=True),
        Index("ix_scene_assets_asset_id", "asset_id"),
    )
    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    scene_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("scenes.id", ondelete="RESTRICT"), nullable=False)
    asset_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("media_assets.id", ondelete="RESTRICT"), nullable=False)
    usage_type: Mapped[str] = mapped_column(String(20), nullable=False)
    sequence_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
