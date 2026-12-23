import os
from pathlib import Path
from dotenv import load_dotenv

_env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(_env_path, override=False)

os.environ["POSTGRES_HOST"] = "localhost"
os.environ["POSTGRES_INTERNAL_PORT"] = "8765"
os.environ["MONGO_HOST"] = "localhost"
os.environ["MONGO_INTERNAL_PORT"] = "27017"
os.environ["REDIS_HOST"] = "localhost"
os.environ["REDIS_INTERNAL_PORT"] = "6380"
os.environ["RABBITMQ_HOST"] = "localhost"

import asyncio
import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient, ASGITransport
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from typing import AsyncGenerator

from src.main import app
from src.config import settings
from src.shared.database import Base


@pytest.fixture(autouse=True)
def mock_ollama():
    import src.services.ai_gateway.service as ai_service
    
    async def fake_call(prompt: str, temperature: float = 0.3) -> str:
        prompt_lower = prompt.lower()
        
        if "задача:" in prompt_lower:
            task_part = prompt_lower.split("задача:", 1)[1]
        else:
            task_part = prompt_lower
        
        if "классифицируй" in prompt_lower:
            if any(w in task_part for w in ["матриц", "определитель", "вектор", "ранг"]):
                return '{"category": "Линейная алгебра", "solution": "Используйте разложение по строке."}'
            elif any(w in task_part for w in ["интеграл", "производн", "предел", "ряд"]):
                return '{"category": "Математический анализ", "solution": "Примените правила дифференцирования."}'
            elif any(w in task_part for w in ["вероятност", "вероятность", "случайн", "матожидан"]):
                return '{"category": "Теория вероятностей", "solution": "Используйте формулу Байеса."}'
            elif any(w in task_part for w in ["дифференциальн", "уравнен", "коши"]):
                return '{"category": "Дифференциальные уравнения", "solution": "Метод вариации постоянных."}'
            else:
                return '{"category": "Высшая математика", "solution": "Стандартное решение."}'
        
        if "сгенерируй" in prompt_lower or "задание" in prompt_lower:
            return "Вычислите определитель матрицы 2x2."
        
        if "проверь" in prompt_lower or "решени" in prompt_lower:
            return '{"is_correct": true, "feedback": "Верно!"}'
        
        return "Mock AI response"
    
    with patch.object(ai_service, "_call_ollama", new_callable=AsyncMock, side_effect=fake_call):
        yield


@pytest.fixture(autouse=True)
def mock_redis():
    import src.services.auth.service as auth_service
    import src.services.ai_gateway.service as ai_service
    
    mock_client = AsyncMock()
    mock_client.setex = AsyncMock()
    mock_client.set = AsyncMock()
    mock_client.delete = AsyncMock()
    
    async def fake_get(key: str):
        if key.startswith("verify_code:"):
            return "123456"
        return None
    
    mock_client.get = fake_get
    
    patches = [
        patch.object(auth_service, "redis_client", mock_client),
        patch.object(ai_service, "redis_client", mock_client),
    ]
    
    for p in patches:
        p.start()
    
    yield mock_client
    
    for p in patches:
        p.stop()


@pytest.fixture(autouse=True)
def mock_smtp():
    with patch("smtplib.SMTP") as mock_smtp_class:
        mock_instance = mock_smtp_class.return_value.__enter__.return_value
        mock_instance.send_message = AsyncMock()
        yield mock_smtp_class


@pytest.fixture(autouse=True)
def mock_rabbitmq_publish():
    with patch("src.shared.rabbitmq.publish_message", new_callable=AsyncMock) as mock:
        yield mock


# @pytest_asyncio.fixture
# async def db_session() -> AsyncGenerator[AsyncSession, None]:
#     engine = create_async_engine(
#         f"postgresql+asyncpg://{settings.POSTGRES_USER}:{settings.POSTGRES_PASSWORD}"
#         f"@localhost:{settings.POSTGRES_INTERNAL_PORT}/{settings.AUTH_DB}",
#         echo=False,
#     )

#     async with engine.begin() as conn:
#         await conn.run_sync(Base.metadata.create_all)

#     async with engine.connect() as connection:
#         trans = await connection.begin()
#         session = AsyncSession(bind=connection, expire_on_commit=False)
#         try:
#             yield session
#         finally:
#             await session.close()
#             await trans.rollback()
#             await connection.close()
    
#     await engine.dispose()

@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    engine = create_async_engine(
        f"postgresql+asyncpg://{settings.POSTGRES_USER}:{settings.POSTGRES_PASSWORD}"
        f"@localhost:{settings.POSTGRES_INTERNAL_PORT}/{settings.AUTH_DB}",
        echo=False,
    )

    from src.services.auth.models import User
    from src.shared.outbox import Outbox
    
    async with engine.begin() as conn:
        await conn.run_sync(
            Base.metadata.create_all,
            tables=[User.__table__, Outbox.__table__]
        )

    async with engine.connect() as connection:
        trans = await connection.begin()
        session = AsyncSession(bind=connection, expire_on_commit=False)
        try:
            yield session
        finally:
            await session.close()
            await trans.rollback()
            await connection.close()
    
    await engine.dispose()


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    from src.services.auth import router as auth_router
    from src.services.forum import router as forum_router
    from src.services.lessons import router as lessons_router
    from src.services.achievements import router as achievements_router

    test_session_maker = async_sessionmaker(
        db_session.bind, class_=AsyncSession, expire_on_commit=False
    )
    auth_router.session_maker = test_session_maker
    forum_router.session_maker = test_session_maker
    lessons_router.session_maker = test_session_maker
    achievements_router.session_maker = test_session_maker

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture
def unique_email():
    import uuid
    return f"test_{uuid.uuid4().hex[:8]}@example.com"


@pytest.fixture
def register_payload(unique_email):
    return {
        "username": f"user_{unique_email.split('@')[0]}",
        "email": unique_email,
        "display_name": "Test User",
        "password": "supersecure123",
    }
