# import os
# import redis.asyncio as aioredis
# from redis.exceptions import RedisError

# REDIS_URL = os.getenv("REDIS_URL")

# redis_client: aioredis.Redis | None = None


# async def init_redis() -> aioredis.Redis:
#     global redis_client
#     redis_client = aioredis.from_url(REDIS_URL, decode_responses=True, socket_connect_timeout=2, socket_timeout=2)
#     try:
#         await redis_client.ping()
#     except RedisError:
#         redis_client = None
#     return redis_client


# async def close_redis():
#     global redis_client
#     if redis_client:
#         await redis_client.close()
#         redis_client = None


# def get_redis() -> aioredis.Redis | None:
#     return redis_client

##############################################
import redis.asyncio as redis
from src.config import settings

redis_client = redis.Redis.from_url(
    settings.get_redis_url(),
    decode_responses=True,
)