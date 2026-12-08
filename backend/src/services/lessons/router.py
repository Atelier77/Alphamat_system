from fastapi import APIRouter, Depends, HTTPException
from uuid import UUID

from src.shared.database import create_db_session
from src.services.lessons.schemas import LessonOut, LessonProgressOut
from src.services.lessons import service

engine, session_maker = create_db_session("lessons_db")

router = APIRouter(prefix="/api/lessons", tags=["Lessons"])


@router.get("/{lesson_id}", response_model=LessonOut)
async def get_lesson(lesson_id: UUID):
    async with session_maker() as db:
        lesson = await service.get_lesson(db, str(lesson_id))
        if not lesson:
            raise HTTPException(status_code=404, detail="Lesson not found")
        return lesson


@router.post("/{lesson_id}/complete", response_model=LessonProgressOut)
async def complete_lesson(lesson_id: UUID):
    # TODO: получить user_id из JWT
    user_id = "00000000-0000-0000-0000-000000000001"
    async with session_maker() as db:
        progress = await service.complete_lesson(db, user_id, str(lesson_id))
        await db.commit()
        return progress
    