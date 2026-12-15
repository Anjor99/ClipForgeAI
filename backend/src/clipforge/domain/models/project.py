import uuid
from datetime import datetime
from sqlalchemy import *
from sqlalchemy.orm import Mapped, mapped_column
from clipforge.infrastructure.database.base import Base

class Project(Base):
    __tablename__ = "projects"
    __table_args__ = (
        CheckConstraint("length(trim(name)) > 0", name="ck_projects_name_not_empty"),
        CheckConstraint("length(trim(niche)) > 0", name="ck_projects_niche_not_empty"),
        CheckConstraint("status IN ('active','paused','archived')", name="ck_projects_status"),
        Index("ix_projects_user_status", "user_id", "status"),
        Index("uq_projects_user_active_name", "user_id", "name", unique=True, sqlite_where=text("status = 'active'")),
    )
    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    niche: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    target_audience: Mapped[str | None] = mapped_column(String(255), nullable=True)
    content_preferences: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="active", server_default=text("'active'"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
