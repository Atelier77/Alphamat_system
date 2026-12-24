import json
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from datetime import datetime, timezone
import re
from src.shared.outbox import Outbox
from src.services.lessons.models import (Course, Topic, Lesson, UserLessonProgress)
from src.services.lessons.schemas import CourseCreate, LessonCreate, TopicCreate
from src.services.ai_gateway.service import (generate_exercise as ai_generate_exercise, verify_solution as ai_verify_solution)
from src.services.achievements.service import check_and_unlock


_SHORT_ANSWER_RE = re.compile(r"^(не\s+знаю|не\s+понял|не\s+решал|пропуск|skip|pass|н/з|нз)\.?$", re.IGNORECASE)


async def create_course(db: AsyncSession, data: CourseCreate) -> Course:
    course = Course(
        title=data.title,
        description=data.description,
        category=data.category,
    )
    db.add(course)
    await db.flush()
    return course


async def list_courses(db: AsyncSession, category: str | None = None) -> list[Course]:
    query = select(Course).options(selectinload(Course.topics).selectinload(Topic.lessons))
    if category:
        query = query.where(Course.category == category)
    result = await db.execute(query)
    return result.scalars().all()


async def get_course(db: AsyncSession, course_id: str) -> Course | None:
    result = await db.execute(
        select(Course)
        .options(selectinload(Course.topics).selectinload(Topic.lessons))
        .where(Course.id == course_id)
    )
    return result.scalar_one_or_none()


async def get_lesson(db: AsyncSession, lesson_id: str) -> Lesson | None:
    result = await db.execute(select(Lesson).where(Lesson.id == lesson_id))
    return result.scalar_one_or_none()


async def complete_lesson(db: AsyncSession, user_id: str, lesson_id: str) -> UserLessonProgress:
    result = await db.execute(
        select(UserLessonProgress).where(UserLessonProgress.user_id == user_id, UserLessonProgress.lesson_id == lesson_id)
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

    count_result = await db.execute(
        select(func.count(UserLessonProgress.id)).where(UserLessonProgress.user_id == user_id, UserLessonProgress.is_completed == True)
        )
    lesson_count = count_result.scalar() or 0
    
    granted = await check_and_unlock(user_id, "lesson_completed", lesson_count)
    
    await db.refresh(progress)
    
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

    return progress, granted


async def get_completed_lesson_ids(db: AsyncSession, user_id: str) -> list[str]:
    result = await db.execute(
        select(UserLessonProgress.lesson_id).where(
            UserLessonProgress.user_id == user_id,
            UserLessonProgress.is_completed == True,
        )
    )
    return [str(r) for r in result.scalars().all()]


async def get_progress(db: AsyncSession, user_id: str, lesson_id: str) -> UserLessonProgress | None:
    result = await db.execute(
        select(UserLessonProgress).where(
            UserLessonProgress.user_id == user_id,
            UserLessonProgress.lesson_id == lesson_id,
        )
    )
    return result.scalar_one_or_none()


async def generate_exercise(theory: str, difficulty: str) -> str:
    return await ai_generate_exercise(theory, difficulty)


async def verify_solution(exercise: str, user_solution: str) -> dict:

    cleaned = (user_solution or "").strip()
    if _SHORT_ANSWER_RE.match(cleaned):
        return {
            "is_correct": False,
            "feedback": "Решение слишком короткое или отсутствует. Опишите ход рассуждения.",
        }
    
    result = await ai_verify_solution(exercise, cleaned)
    try:
        import json
        if isinstance(result, str):
            result = json.loads(result)
        return {
            "is_correct": result.get("is_correct", False),
            "feedback": result.get("feedback", "No feedback"),
        }
    except Exception:
        return {
            "is_correct": False,
            "feedback": "Failed to parse AI response",
        }
    