from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from src.shared.database import create_db_session
from src.services.forum.schemas import ThreadCreate, ThreadOut
from src.services.forum import service

engine, session_maker = create_db_session("forum_db")

router = APIRouter(prefix="/api/forum", tags=["Forum"])


@router.post("/threads", response_model=ThreadOut, status_code=201)
async def create_thread(data: ThreadCreate):
    # TODO: получить пользователя из JWT через get_current_user
    async with session_maker() as db:
        thread = await service.create_thread(
            db, data,
            author_id="00000000-0000-0000-0000-000000000001",
            author_username="test_user",
            author_display_name="Test User",
        )
        await db.commit()
        return thread


@router.get("/threads", response_model=dict)
async def list_threads(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
):
    async with session_maker() as db:
        return await service.get_threads(db, page, limit)
    