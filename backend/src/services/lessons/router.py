from fastapi import APIRouter, Depends, HTTPException, Query, Request
from uuid import UUID
from typing import Optional
from pydantic import BaseModel
from src.shared.database import create_db_session
from src.shared.deps import get_current_user_factory
from src.services.lessons.schemas import (LessonOut, LessonProgressOut, CourseCreate, CourseOut, TopicCreate, TopicOut, LessonCreate, ExerciseRequest, ExerciseResponse, VerifySolutionRequest, VerifySolutionResponse, CompleteLessonResponse)
from src.services.lessons import service
from src.services.auth import router as auth_router_module


engine, session_maker = create_db_session("lessons_db")


from src.services.auth.models import User
from src.services.auth.router import session_maker as auth_session_maker

get_current_user = get_current_user_factory(User, auth_router_module)

router = APIRouter(prefix="/api/lessons", tags=["Lessons"])


@router.post("/courses", response_model=CourseOut, status_code=201)
async def create_course(data: CourseCreate, current_user: User = Depends(get_current_user)):
    if current_user.role not in ["admin", "moderator"]:
        raise HTTPException(status_code=403, detail="Only admins can create courses")
    
    async with session_maker() as db:
        course = await service.create_course(db, data)
        await db.commit()
        return course


@router.get("/courses", response_model=list[CourseOut])
async def list_courses(category: Optional[str] = None):
    async with session_maker() as db:
        return await service.list_courses(db, category)


@router.get("/me/progress", response_model=list[UUID])
async def get_my_progress(current_user: User = Depends(get_current_user)):
    async with session_maker() as db:
        return await service.get_completed_lesson_ids(db, str(current_user.id))

    
@router.get("/courses/{course_id}", response_model=CourseOut)
async def get_course(course_id: UUID):
    async with session_maker() as db:
        course = await service.get_course(db, str(course_id))
        if not course:
            raise HTTPException(status_code=404, detail="Course not found")
        return course


@router.get("/{lesson_id}", response_model=LessonOut)
async def get_lesson(lesson_id: UUID):
    async with session_maker() as db:
        lesson = await service.get_lesson(db, str(lesson_id))
        if not lesson:
            raise HTTPException(status_code=404, detail="Lesson not found")
        return lesson


@router.post("/{lesson_id}/complete", response_model=CompleteLessonResponse)
async def complete_lesson(lesson_id: UUID, current_user: User = Depends(get_current_user)):
    async with session_maker() as db:
        progress, granted = await service.complete_lesson(db, str(current_user.id), str(lesson_id))
        await db.commit()
        return {"progress": progress, "granted_achievements": granted}


@router.get("/progress/{lesson_id}", response_model=LessonProgressOut)
async def get_lesson_progress(lesson_id: UUID, current_user: User = Depends(get_current_user)):
    async with session_maker() as db:
        progress = await service.get_progress(db, str(current_user.id), str(lesson_id))
        if not progress:
            raise HTTPException(status_code=404, detail="Progress not found")
        return progress


@router.post("/{lesson_id}/exercise", response_model=ExerciseResponse)
async def generate_exercise(lesson_id: UUID, data: ExerciseRequest, request: Request, current_user: User = Depends(get_current_user)):
    print(f"DEBUG AUTH HEADER: {request.headers.get('authorization')}", flush=True)
    print(f"DEBUG USER: {current_user.id if current_user else None}", flush=True)
    async with session_maker() as db:
        lesson = await service.get_lesson(db, str(lesson_id))
        if not lesson:
            raise HTTPException(status_code=404, detail="Lesson not found")
        print(f"DEBUG: calling Ollama for lesson {lesson_id}...", flush=True)
        exercise = await service.generate_exercise(lesson.theory, data.difficulty)
        print(f"DEBUG: Ollama returned {len(exercise)} chars", flush=True)
        return {"exercise": exercise, "lesson_id": str(lesson_id)}


@router.post("/{lesson_id}/verify", response_model=VerifySolutionResponse)
async def verify_solution(lesson_id: UUID, data: VerifySolutionRequest, current_user: User = Depends(get_current_user)):
    async with session_maker() as db:
        lesson = await service.get_lesson(db, str(lesson_id))
        if not lesson:
            raise HTTPException(status_code=404, detail="Lesson not found")
        
        result = await service.verify_solution(data.exercise, data.user_solution)
        return result
    