from motor.motor_asyncio import AsyncIOMotorClient
from src.config import settings

mongo_client = AsyncIOMotorClient(settings.get_mongo_url())
mongo_db = mongo_client[settings.MONGO_DB]


async def init_mongo_indexes():
    await mongo_db.inbox.create_index("message_id", unique=True)
    await mongo_db.notifications.create_index("user_id")
    await mongo_db.notifications.create_index("created_at")
    await mongo_db.audit_logs.create_index("created_at", expireAfterSeconds=30 * 24 * 3600)
    