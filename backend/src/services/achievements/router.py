from fastapi import APIRouter, Depends, HTTPException
from uuid import UUID

from src.shared.database import create_db_session
from src.services.achievements.schemas import AchievementOut
from src.services.achievements.models import UserAchievement
from sqlalchemy import select

engine, session_maker = create_db_session("achievements_db")

router = APIRouter(prefix="/api/achievements", tags=["Achievements"])


@router.get("/user/{user_id}", response_model=list[AchievementOut])
async def get_user_achievements(user_id: UUID):
    async with session_maker() as db:
        result = await db.execute(
            select(UserAchievement).where(UserAchievement.user_id == user_id)
        )
        achievements = result.scalars().all()
        return achievements
