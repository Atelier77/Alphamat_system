from fastapi import APIRouter, Depends, HTTPException
from uuid import UUID

from src.shared.database import create_db_session
from src.shared.deps import get_current_user_factory
from src.services.achievements.schemas import AchievementOut, AchievementDefinitionOut, UserAchievementOut
from src.services.achievements.models import UserAchievement, AchievementDefinition
from src.services.auth.models import User
from src.services.auth.router import session_maker as auth_session_maker
from sqlalchemy import select
from src.services.auth import router as auth_router_module


engine, session_maker = create_db_session("achievements_db")

get_current_user = get_current_user_factory(User, auth_router_module)

router = APIRouter(prefix="/api/achievements", tags=["Achievements"])


@router.get("/me", response_model=list[UserAchievementOut])
async def get_my_achievements(current_user: User = Depends(get_current_user)):
    async with session_maker() as db:
        result = await db.execute(
            select(
                UserAchievement.id,
                UserAchievement.achievement_id,
                UserAchievement.user_id,
                UserAchievement.unlocked_at,
                AchievementDefinition.name,
                AchievementDefinition.description,
                AchievementDefinition.icon_url,
            )
            .join(AchievementDefinition, UserAchievement.achievement_id == AchievementDefinition.id)
            .where(UserAchievement.user_id == current_user.id)
            .order_by(UserAchievement.unlocked_at.desc())
        )
        return result.all()


@router.get("/all", response_model=list[AchievementDefinitionOut])
async def list_all_achievements():
    async with session_maker() as db:
        result = await db.execute(select(AchievementDefinition))
        return result.scalars().all()
    