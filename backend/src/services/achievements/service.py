import json
from uuid import UUID
from datetime import datetime, timezone
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from src.shared.database import create_db_session
from src.services.achievements.models import AchievementDefinition, UserAchievement

_achievements_engine, _achievements_session_maker = create_db_session("achievements_db")


def _to_uuid(value) -> UUID:
    if isinstance(value, UUID):
        return value
    return UUID(str(value))


ACHIEVEMENT_TRIGGERS = {
    "lesson_completed": [
        {"name": "Первые шаги", "description": "Завершите первый урок", "count": 1},
        {"name": "Усердный ученик", "description": "Завершите 5 уроков", "count": 5},
        {"name": "Математик", "description": "Завершите 10 уроков", "count": 10},
    ],
    "thread_created": [
        {"name": "Первый вопрос", "description": "Создайте первый тред на форуме", "count": 1},
        {"name": "Активный участник", "description": "Создайте 10 тредов", "count": 10},
    ],
    "comment_posted": [
        {"name": "Первый комментарий", "description": "Оставьте первый комментарий", "count": 1},
        {"name": "Дискуссант", "description": "Оставьте 10 комментариев", "count": 10},
    ],
    "exercise_solved": [
        {"name": "AI-решатель", "description": "Решите 5 AI-заданий", "count": 5},
        {"name": "Мастер задач", "description": "Решите 20 AI-заданий", "count": 20},
    ],
}


async def check_and_unlock(user_id: str, event_type: str, current_count: int) -> list[dict]:
    unlocked = []
    triggers = ACHIEVEMENT_TRIGGERS.get(event_type, [])

    user_uuid = _to_uuid(user_id)

    async with _achievements_session_maker() as db:
        for trigger in triggers:
            if current_count < trigger["count"]:
                continue
            
            existing = await db.execute(
                        select(UserAchievement).where(
                            UserAchievement.user_id == user_uuid,
                            UserAchievement.achievement_id == AchievementDefinition.id,
                            AchievementDefinition.name == trigger["name"]
                            )
                        )
            if existing.scalar_one_or_none():
                continue
            
            definition = await _get_or_create_definition(db, trigger)
            
            achievement = UserAchievement(
                user_id=user_uuid,
                achievement_id=definition.id,
                unlocked_at=datetime.now(timezone.utc),
            )
            db.add(achievement)
            unlocked.append({
                "id": str(definition.id),
                "name": trigger["name"],
                "description": trigger["description"],
                "icon_url": definition.icon_url or "🏆",
            })
        
        if unlocked:
            await db.commit()
    
    return unlocked


async def _get_or_create_definition(db: AsyncSession, trigger: dict) -> AchievementDefinition:
    result = await db.execute(
        select(AchievementDefinition).where(AchievementDefinition.name == trigger["name"])
    )
    definition = result.scalar_one_or_none()
    
    if not definition:
        definition = AchievementDefinition(
            name=trigger["name"],
            description=trigger["description"],
            trigger_event="generic",
            trigger_count=trigger["count"],
        )
        db.add(definition)
        await db.flush()
    
    return definition