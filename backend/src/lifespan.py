from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy import text

from src.database import engine, close_engine
from src.redis_client import init_redis, close_redis

@asynccontextmanager
async def lifespan(app: FastAPI):

    print("[lifespan] startup: initializing Redis cache...")
    await init_redis()

    print("lifespan startup: initializing database engine...")
    async with engine.connect() as conn:
        await conn.execute(text("SELECT 1"))
    print("lifespan startup: database ready")

    yield

    print("lifespan shutdown")
    await close_redis()
    await close_engine()
    print("lifespan shutdown: complete")