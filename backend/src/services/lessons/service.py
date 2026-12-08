import json
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone

from src.shared.outbox import Outbox
from src.services.lessons.models import Lesson, UserLessonProgress


async def get_lesson(db: AsyncSession, lesson_id: str) -> Lesson | None:
    result = await db.execute(select(Lesson).where(Lesson.id == lesson_id))
    return result.scalar_one_or_none()


async def complete_lesson(
    db: AsyncSession, user_id: str, lesson_id: str
) -> UserLessonProgress:
    result = await db.execute(
        select(UserLessonProgress).where(
            UserLessonProgress.user_id == user_id,
            UserLessonProgress.lesson_id == lesson_id,
        )
    )
    progress = result.scalar_one_or_none()

    if not progress:
        progress = UserLessonProgress(
            user_id=user_id,
            lesson_id=lesson_id,
            is_completed=True,
            completed_at=datetime.now(timezone.utc),
        )
        db.add(progress)
    else:
        progress.is_completed = True
        progress.completed_at = datetime.now(timezone.utc)

    await db.flush()

    event_payload = {
        "user_id": user_id,
        "lesson_id": lesson_id,
        "completed_at": progress.completed_at.isoformat(),
    }
    outbox_event = Outbox(
        event_type="lesson.completed",
        aggregate_type="UserLessonProgress",
        aggregate_id=str(progress.id),
        payload=json.dumps(event_payload),
    )
    db.add(outbox_event)

    return progress
