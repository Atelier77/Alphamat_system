import json
import logging
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from src.shared.outbox import Outbox
from src.services.forum.models import Thread, Comment
from src.services.forum.schemas import ThreadCreate
from src.services.ai_gateway.service import classify_and_solve
from src.services.achievements.service import check_and_unlock


logger = logging.getLogger(__name__)


async def create_thread(db: AsyncSession, data: ThreadCreate, author_id: str, author_username: str, author_display_name: str) -> Thread:
    try:
        category, ai_solution = await classify_and_solve(data.description)

    except Exception as e:
        logger.warning(f"AI classification failed, using fallback: {e}")
        category = "Высшая математика"
        ai_solution = (
            "Автоматическое решение временно недоступно. "
            "Сообщество поможет вам разобраться с задачей."
        )

    thread = Thread(
        title=data.title,
        description=data.description,
        category=category,
        author_id=author_id,
        author_username=author_username,
        author_display_name=author_display_name,
    )
    db.add(thread)
    await db.flush()
    await db.refresh(thread)

    ai_comment = Comment(
        content=ai_solution,
        is_ai_generated=True,
        thread_id=thread.id,
        author_id="00000000-0000-0000-0000-000000000000",
        author_username="llama3.2_ai",
    )
    db.add(ai_comment)

    thread.comments_count = 1
    await db.flush()

    count_result = await db.execute(
        select(func.count(Thread.id)).where(Thread.author_id == author_id)
        )
    
    thread_count = count_result.scalar() or 0
    
    granted = await check_and_unlock(author_id, "thread_created", thread_count)

    event_payload = {
        "thread_id": str(thread.id),
        "title": thread.title,
        "category": thread.category,
        "author_id": str(thread.author_id),
        "author_username": author_username,
    }

    outbox_event = Outbox(
        event_type="thread.created",
        aggregate_type="Thread",
        aggregate_id=str(thread.id),
        payload=json.dumps(event_payload),
    )
    db.add(outbox_event)

    return thread, granted


async def get_threads(db: AsyncSession, page: int = 1, limit: int = 20) -> dict:
    offset = (page - 1) * limit
    
    threads_result = await db.execute(
        select(Thread)
        .order_by(Thread.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    threads = threads_result.scalars().all()

    count_result = await db.execute(select(func.count(Thread.id)))
    total = count_result.scalar() or 0

    return {
        "threads": threads,
        "total": total,
        "page": page,
        "pages": max(1, (total + limit - 1) // limit),
    }


async def get_thread_by_id(db: AsyncSession, thread_id) -> Thread | None:
    result = await db.execute(select(Thread).where(Thread.id == thread_id))
    return result.scalar_one_or_none()


async def get_thread_comments(db: AsyncSession, thread_id, page: int = 1, limit: int = 50) -> list[Comment]:
    offset = (page - 1) * limit
    result = await db.execute(
        select(Comment)
        .where(Comment.thread_id == thread_id)
        .order_by(Comment.created_at.asc())
        .offset(offset)
        .limit(limit)
    )
    return result.scalars().all()


async def add_comment(db: AsyncSession, thread_id, author_id, author_username: str, content: str) -> Comment:
    thread = await get_thread_by_id(db, thread_id)
    if not thread:
        raise ValueError("Thread not found")

    comment = Comment(
        content=content,
        is_ai_generated=False,
        thread_id=thread_id,
        author_id=author_id,
        author_username=author_username,
    )
    db.add(comment)

    thread.comments_count += 1
    await db.flush()
    await db.refresh(comment)

    count_result = await db.execute(
        select(func.count(Comment.id)).where(Comment.author_id == author_id)
        )
    
    comment_count = count_result.scalar() or 0
    
    granted = await check_and_unlock(author_id, "comment_posted", comment_count)

    return comment, granted


async def get_user_stats(db: AsyncSession, user_id: str) -> dict:
    threads_result = await db.execute(
        select(func.count(Thread.id)).where(Thread.author_id == user_id)
    )
    threads_count = threads_result.scalar() or 0

    comments_result = await db.execute(
        select(func.count(Comment.id)).where(Comment.author_id == user_id)
    )
    comments_count = comments_result.scalar() or 0

    return {
        "threads_count": threads_count,
        "comments_count": comments_count,
    }
