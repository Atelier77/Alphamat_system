from fastapi import APIRouter, Depends, HTTPException, Query
from uuid import UUID
from pydantic import BaseModel

from src.shared.database import create_db_session
from src.shared.deps import get_current_user_factory
from src.services.forum.schemas import (ThreadCreate, ThreadOut, CommentOut, CommentCreate, ThreadListResponse, ThreadResponse, CommentResponse)
from src.services.forum import service
from src.services.auth.models import User
from src.services.auth.router import session_maker as auth_session_maker
from src.services.auth import router as auth_router_module


engine, session_maker = create_db_session("forum_db")
get_current_user = get_current_user_factory(User, auth_router_module)

router = APIRouter(prefix="/api/forum", tags=["Forum"])


@router.get("/me/stats", response_model=dict)
async def get_my_stats(current_user: User = Depends(get_current_user)):
    async with session_maker() as db:
        return await service.get_user_stats(db, str(current_user.id))
    

@router.post("/threads", response_model=ThreadResponse, status_code=201)
async def create_thread(data: ThreadCreate, current_user: User = Depends(get_current_user)):
    try:
        async with session_maker() as db:
            thread, granted = await service.create_thread(
                db, 
                data,
                author_id=str(current_user.id),
                author_username=current_user.username,
                author_display_name=current_user.display_name,
            )
            await db.commit()
            await db.refresh(thread)
            return {"thread": thread, "granted_achievements": granted}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/threads", response_model=ThreadListResponse)
async def list_threads(page: int = Query(1, ge=1), limit: int = Query(20, ge=1, le=100)):
    async with session_maker() as db:
        return await service.get_threads(db, page, limit)


@router.get("/threads/{thread_id}", response_model=ThreadOut)
async def get_thread(thread_id: UUID):
    async with session_maker() as db:
        thread = await service.get_thread_by_id(db, thread_id)
        if not thread:
            raise HTTPException(status_code=404, detail="Thread not found")
        return thread


@router.get("/threads/{thread_id}/comments", response_model=list[CommentOut])
async def get_thread_comments(thread_id: UUID, page: int = Query(1, ge=1), limit: int = Query(50, ge=1, le=200)):
    async with session_maker() as db:
        return await service.get_thread_comments(db, thread_id, page, limit)


@router.post("/threads/{thread_id}/comments", response_model=CommentResponse, status_code=201)
async def add_comment(thread_id: UUID, data: CommentCreate, current_user: User = Depends(get_current_user)):
    try:
        async with session_maker() as db:
            comment, granted = await service.add_comment(
                db,
                thread_id=thread_id,
                author_id=current_user.id,
                author_username=current_user.username,
                content=data.content,
            )
            await db.commit()
            return {"comment": comment, "granted_achievements": granted}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    