import json
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone

from src.services.achievements.models import AchievementDefinition, UserAchievement
from src.services.lessons.models import UserLessonProgress


ACHIEVEMENT_TRIGGERS = {
    "lesson.completed": {
        "count_5": {
            "name": "Первые шаги",
            "description": "Пройдите 5 уроков",
            "count": 5,
        },
        "count_10": {
            "name": "Ученик",
            "description": "Пройдите 10 уроков",
            "count": 10,
        },
        "count_50": {
            "name": "Знаток",
            "description": "Пройдите 50 уроков",
            "count": 50,
        },
    },
    "thread.created": {
        "count_1": {
            "name": "Первый вопрос",
            "description": "Создайте первый тред на форуме",
            "count": 1,
        },
        "count_10": {
            "name": "Активный участник",
            "description": "Создайте 10 тредов",
            "count": 10,
        },
    },
}


async def check_and_unlock(db: AsyncSession, user_id: str, event_type: str, event_payload: dict) -> list[UserAchievement]:
   
    unlocked = []
    
    triggers = ACHIEVEMENT_TRIGGERS.get(event_type, {})
    
    for trigger_key, trigger_data in triggers.items():
        existing = await db.execute(
            select(UserAchievement).join(AchievementDefinition).where(
                UserAchievement.user_id == user_id,
                AchievementDefinition.name == trigger_data["name"],
            )
        )
        if existing.scalar_one_or_none():
            continue

        count = await _get_event_count(db, user_id, event_type)
        
        if count >= trigger_data["count"]:
            definition = await _get_or_create_definition(db, trigger_data["name"], trigger_data["description"], event_type)
            
            achievement = UserAchievement(
                user_id=user_id,
                achievement_id=definition.id,
            )
            db.add(achievement)
            unlocked.append({
                "achievement": achievement,
                "name": trigger_data["name"],
                "description": trigger_data["description"],
            })

    if unlocked:
        await db.flush()
    
    return unlocked


async def _get_event_count(db: AsyncSession, user_id: str, event_type: str) -> int:
    if event_type == "lesson.completed":
        result = await db.execute(
            select(func.count()).select_from(UserLessonProgress).where(
                UserLessonProgress.user_id == user_id,
                UserLessonProgress.is_completed == True,
            )
        )
        return result.scalar() or 0
    
    return 0


async def _get_or_create_definition(db: AsyncSession, name: str, description: str, trigger_event: str) -> AchievementDefinition:
    result = await db.execute(
        select(AchievementDefinition).where(AchievementDefinition.name == name)
    )
    definition = result.scalar_one_or_none()
    
    if not definition:
        definition = AchievementDefinition(
            name=name,
            description=description,
            trigger_event=trigger_event,
            trigger_count=1,
        )
        db.add(definition)
        await db.flush()
    
    return definition
