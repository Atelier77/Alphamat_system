from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class NotificationOut(BaseModel):
    id: str
    user_id: str | None = None
    type: str
    title: str
    body: str
    is_read: bool = False
    created_at: datetime


class EmailRequest(BaseModel):
    type: str
    email: EmailStr
    params: dict
    