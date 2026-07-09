import uuid
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class ResumeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    filename: str
    size_bytes: int
    mime_type: str
    created_at: datetime
    updated_at: datetime


class ResumeRenameRequest(BaseModel):
    filename: str = Field(..., min_length=1, max_length=255)
