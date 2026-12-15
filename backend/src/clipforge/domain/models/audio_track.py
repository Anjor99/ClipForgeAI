import uuid
from datetime import datetime
from sqlalchemy import *
from sqlalchemy.orm import Mapped, mapped_column
from clipforge.infrastructure.database.base import Base

class AudioTrack(Base):
    __tablename__ = "audio_tracks"
    __table_args__ = (
        CheckConstraint("track_type IN ('narration','background_music','sound_effect')", name="ck_audio_tracks_type"),
        CheckConstraint("status IN ('queued','processing','available','failed','missing')", name="ck_audio_tracks_status"),
        CheckConstraint("sequence_order >= 0", name="ck_audio_tracks_sequence_nonnegative"),
        Index("uq_audio_tracks_render_sequence", "render_id", "sequence_order", unique=True),
        Index("ix_audio_tracks_render_type", "render_id", "track_type"),
    )
    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    render_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("video_renders.id", ondelete="RESTRICT"), nullable=False)
    track_type: Mapped[str] = mapped_column(String(30), nullable=False)
    file_path: Mapped[str] = mapped_column(Text, nullable=False)
    provider: Mapped[str | None] = mapped_column(String(100), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="available", nullable=False)
    sequence_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
