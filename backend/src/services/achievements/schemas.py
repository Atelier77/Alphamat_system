from pydantic import BaseModel, ConfigDict
from uuid import UUID
from datetime import datetime


class AchievementOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str
    icon_url: str | None = None
    unlocked_at: datetime
    