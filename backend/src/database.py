from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from src.config import settings


class Base(DeclarativeBase):
    pass


engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.APP_DEBUG,
    pool_size=settings.DB_POOL_SIZE,
    max_overflow=settings.DB_MAX_OVERFLOW,
    pool_timeout=settings.DB_POOL_TIMEOUT,
    pool_recycle=settings.DB_POOL_RECYCLE, 
    pool_pre_ping=True,
)

print(
    f"[db] pool_size={settings.DB_POOL_SIZE} "
    f"max_overflow={settings.DB_MAX_OVERFLOW} "
    f"max_total_per_replica={settings.DB_POOL_SIZE + settings.DB_MAX_OVERFLOW} "
    f"pool_timeout={settings.DB_POOL_TIMEOUT}s "
    f"pool_recycle={settings.DB_POOL_RECYCLE}s",
    flush=True,
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession, expire_on_commit=False, autoflush=False
)


async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def close_engine() -> None:
    await engine.dispose()
