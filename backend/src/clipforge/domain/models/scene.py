import uuid
from datetime import datetime
from sqlalchemy import *
from sqlalchemy.orm import Mapped, mapped_column
from clipforge.infrastructure.database.base import Base

class Scene(Base):
    __tablename__ = "scenes"
    __table_args__ = (
        CheckConstraint("scene_number > 0", name="ck_scenes_number_positive"),
        CheckConstraint("duration_seconds > 0", name="ck_scenes_duration_positive"),
        Index("uq_scenes_script_scene_number", "script_id", "scene_number", unique=True),
    )
    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    script_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("scripts.id", ondelete="RESTRICT"), nullable=False)
    scene_number: Mapped[int] = mapped_column(Integer, nullable=False)
    narration: Mapped[str] = mapped_column(Text, nullable=False)
    visual_description: Mapped[str] = mapped_column(Text, nullable=False)
    duration_seconds: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
