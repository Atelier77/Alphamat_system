from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID
from datetime import datetime
from typing import Optional


class ThreadCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(..., min_length=5, max_length=200)
    description: str = Field(..., min_length=10)


class ThreadOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    description: str
    image_url: Optional[str] = None
    category: Optional[str] = None
    author_id: UUID
    author_username: str
    author_display_name: str
    comments_count: int
    created_at: datetime


class CommentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    content: str = Field(..., min_length=1, max_length=5000)

    
class CommentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    content: str
    is_ai_generated: bool
    author_username: str
    created_at: datetime

class ThreadListResponse(BaseModel):
    threads: list[ThreadOut]
    total: int
    page: int
    pages: int

class ThreadResponse(BaseModel):
    thread: ThreadOut
    granted_achievements: list[dict] = []

class CommentResponse(BaseModel):
    comment: CommentOut
    granted_achievements: list[dict] = []
    