import uuid
from datetime import datetime
from typing import Any
from pydantic import BaseModel, ConfigDict, Field


# --- Enums as string literals ---

class ApplicationCreate(BaseModel):
    company: str = Field(..., min_length=1, max_length=255)
    title: str = Field(..., min_length=1, max_length=255)
    status: str = Field(default="wishlist")
    priority: str = Field(default="medium")
    source: str = Field(default="other")
    url: str | None = Field(default=None, max_length=1024)
    salary_range: str | None = Field(default=None, max_length=255)
    notes: str | None = None
    resume_id: uuid.UUID | None = None
    applied_at: datetime | None = None
    tags: list[str] = Field(default_factory=list)


class ApplicationUpdate(BaseModel):
    company: str | None = Field(default=None, min_length=1, max_length=255)
    title: str | None = Field(default=None, min_length=1, max_length=255)
    status: str | None = None
    priority: str | None = None
    source: str | None = None
    url: str | None = None
    salary_range: str | None = None
    notes: str | None = None
    resume_id: uuid.UUID | None = None
    applied_at: datetime | None = None
    tags: list[str] | None = None


class TagResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    tag: str


class ApplicationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    company: str
    title: str
    status: str
    priority: str
    source: str
    url: str | None
    salary_range: str | None
    notes: str | None
    resume_id: uuid.UUID | None
    applied_at: datetime | None
    created_at: datetime
    updated_at: datetime
    tags: list[TagResponse] = []


class ApplicationListResponse(BaseModel):
    items: list[ApplicationResponse]
    total: int
    skip: int
    limit: int


class ActivityLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    application_id: uuid.UUID | None
    activity_type: str
    description: str
    event_metadata: dict[str, Any] | None
    created_at: datetime
