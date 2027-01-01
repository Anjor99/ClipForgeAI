from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    niche: str = Field(min_length=1, max_length=100)
    description: str | None = None
    target_audience: str | None = None
    content_preferences: dict = Field(default_factory=dict)


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    niche: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = None
    target_audience: str | None = None
    content_preferences: dict | None = None
    status: str | None = None


class ProjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    niche: str
    description: str | None
    target_audience: str | None
    content_preferences: dict
    status: str
    created_at: datetime
    updated_at: datetime