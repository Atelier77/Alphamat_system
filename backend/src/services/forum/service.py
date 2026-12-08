import json
import httpx
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from src.shared.outbox import Outbox
from src.services.forum.models import Thread, Comment
from src.services.forum.schemas import ThreadCreate
from src.config import settings


async def classify_with_grok(description: str) -> tuple[str, str]:
    prompt = f"""Классифицируй задачу по теме высшей математики (линейная алгебра, математический анализ, теория вероятностей, дифференциальные уравнения, дискретная математика) и дай краткое решение.

Задача: {description}

Ответь в формате JSON:
{{"category": "...", "solution": "..."}}"""

    async with httpx.AsyncClient() as client:
        response = await client.post(
            settings.GROK_API_URL,
            headers={
                "Authorization": f"Bearer {settings.GROK_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.3,
            },
            timeout=30.0,
        )
        response.raise_for_status()
        data = response.json()
        content = data["choices"][0]["message"]["content"]
        return "Высшая математика", content


async def create_thread(
    db: AsyncSession,
    data: ThreadCreate,
    author_id: str,
    author_username: str,
    author_display_name: str,
) -> Thread:
    category, ai_solution = await classify_with_grok(data.description)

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

    ai_comment = Comment(
        content=ai_solution,
        is_ai_generated=True,
        thread_id=thread.id,
        author_id="00000000-0000-0000-0000-000000000000",
        author_username="grok_ai",
    )
    db.add(ai_comment)

    thread.comments_count = 1
    await db.flush()

    event_payload = {
        "thread_id": str(thread.id),
        "title": thread.title,
        "category": thread.category,
        "author_id": str(thread.author_id),
    }
    outbox_event = Outbox(
        event_type="thread.created",
        aggregate_type="Thread",
        aggregate_id=str(thread.id),
        payload=json.dumps(event_payload),
    )
    db.add(outbox_event)

    return thread


async def get_threads(db: AsyncSession, page: int = 1, limit: int = 20) -> dict:
    offset = (page - 1) * limit
    result = await db.execute(
        select(Thread).order_by(Thread.created_at.desc()).offset(offset).limit(limit)
    )
    threads = result.scalars().all()

    count_result = await db.execute(select(func.count(Thread.id)))
    total = count_result.scalar()

    return {
        "threads": threads,
        "total": total,
        "page": page,
        "pages": (total + limit - 1) // limit,
    }
