from pydantic import BaseModel, ConfigDict
from uuid import UUID
from datetime import datetime
from typing import Optional


class AchievementOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
    description: str
    icon_url: Optional[str] = None
    trigger_event: Optional[str] = None
    trigger_count: Optional[int] = None
    created_at: Optional[datetime] = None


class UserAchievementOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    achievement_id: UUID
    user_id: UUID
    unlocked_at: datetime
    name: str
    description: str
    icon_url: Optional[str] = None


class AchievementDefinitionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
    description: str
    trigger_event: str
    trigger_count: int
    icon_url: Optional[str] = None
    created_at: datetime
    