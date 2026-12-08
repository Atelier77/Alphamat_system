import json
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone

from src.services.achievements.models import AchievementDefinition, UserAchievement


async def check_and_unlock(db: AsyncSession, user_id: str, event_type: str, event_payload: dict) -> list[UserAchievement]:
    result = await db.execute(
        select(AchievementDefinition).where(
            AchievementDefinition.trigger_event == event_type
        )
    )
    definitions = result.scalars().all()

    unlocked = []
    for definition in definitions:
        existing = await db.execute(
            select(UserAchievement).where(
                UserAchievement.user_id == user_id,
                UserAchievement.achievement_id == definition.id,
            )
        )
        if existing.scalar_one_or_none():
            continue

        # TODO: проверить trigger_count (например, "пройти 5 уроков")
        achievement = UserAchievement(
            user_id=user_id,
            achievement_id=definition.id,
        )
        db.add(achievement)
        unlocked.append(achievement)

    await db.flush()
    return unlocked
