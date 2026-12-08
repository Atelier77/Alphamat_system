from fastapi import APIRouter
from motor.motor_asyncio import AsyncIOMotorDatabase
from src.shared.mongo import mongo_db

router = APIRouter(prefix="/api/notifications", tags=["Notifications"])


@router.get("/user/{user_id}")
async def get_user_notifications(user_id: str, limit: int = 50):
    cursor = (
        mongo_db.notifications.find({"user_id": user_id})
        .sort("created_at", -1)
        .limit(limit)
    )
    notifications = await cursor.to_list(length=limit)
    for n in notifications:
        n["_id"] = str(n["_id"])
    return notifications
