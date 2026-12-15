import uuid
from datetime import datetime
from sqlalchemy import *
from sqlalchemy.orm import Mapped, mapped_column
from clipforge.infrastructure.database.base import Base

class PlatformAccount(Base):
    __tablename__ = "platform_accounts"
    __table_args__ = (
        CheckConstraint("platform IN ('youtube','instagram')", name="ck_platform_accounts_platform"),
        CheckConstraint("connection_status IN ('connected','expired','disconnected','error')", name="ck_platform_accounts_connection_status"),
        Index("uq_platform_accounts_platform_external_id", "platform", "platform_account_id", unique=True),
        Index("ix_platform_accounts_project_platform", "project_id", "platform"),
        Index("ix_platform_accounts_project_connection_status", "project_id", "connection_status"),
    )
    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("projects.id", ondelete="RESTRICT"), nullable=False)
    platform: Mapped[str] = mapped_column(String(20), nullable=False)
    platform_account_id: Mapped[str] = mapped_column(String(255), nullable=False)
    account_name: Mapped[str] = mapped_column(String(150), nullable=False)
    connection_status: Mapped[str] = mapped_column(String(20), default="disconnected", nullable=False)
    token_reference: Mapped[str | None] = mapped_column(String(255), nullable=True)
    connected_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
