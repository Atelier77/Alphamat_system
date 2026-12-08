import asyncio
import json
import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from src.shared.outbox import Outbox
import aio_pika
from sqlalchemy import select, update
from sqlalchemy.exc import SQLAlchemyError
from src.config import settings
from src.shared.rabbitmq import (connect_rabbitmq, close_rabbitmq, publish_message)
from src.shared.mongo import init_mongo_indexes, mongo_db
from src.services.notification.service import (process_email_requested, process_achievement_unlocked)
from src.services.achievements.service import check_and_unlock
from src.services.achievements.models import UserAchievement
from src.services.achievements.models import AchievementDefinition
from src.shared.database import create_db_session


logger = logging.getLogger(__name__)


async def run_relay(service_name: str, session_maker, queue_name: str):
    
    poll_interval = settings.RELAY_POLL_INTERVAL_SECONDS
    max_attempts = settings.RELAY_MAX_ATTEMPTS

    logger.info(f"Relay started for {service_name} -> {queue_name}")

    while True:
        try:
            async with session_maker() as db:
                result = await db.execute(select(Outbox).where(Outbox.is_processed == False, Outbox.attempts < max_attempts).order_by(Outbox.created_at).limit(10))
                events = result.scalars().all()
                for event in events:
                    try:
                        message_id = await publish_message(queue_name, json.loads(event.payload))
                        event.is_processed = True
                        event.processed_at = datetime.now(timezone.utc)
                        event.last_error = None
                        await db.commit()

                        logger.info(f"Published event {event.event_type} " f"(id={event.id}, message_id={message_id})")

                    except Exception as e:
                        event.attempts += 1
                        event.last_error = str(e)
                        await db.commit()
                        logger.error(
                            f"Failed to publish event {event.id}: {e}"
                        )

        except SQLAlchemyError as e:
            logger.error(f"Database error in relay {service_name}: {e}")
        except Exception as e:
            logger.error(f"Unexpected error in relay {service_name}: {e}")

        await asyncio.sleep(poll_interval)


async def consume_email_requested(message: aio_pika.IncomingMessage):
    async with message.process():
        message_id = message.message_id
        event_data = json.loads(message.body)

        logger.info(f"Processing email.requested (message_id={message_id})")

        success = await process_email_requested(mongo_db, message_id, event_data)

        if not success:
            logger.info(f"Duplicate message {message_id}, skipped")


async def consume_achievement_events(message: aio_pika.IncomingMessage):
    async with message.process():
        message_id = message.message_id
        event_data = json.loads(message.body)

        logger.info(f"Processing achievement event (message_id={message_id})")

        try:
            await mongo_db.inbox.insert_one({
                "message_id": message_id,
                "event_type": "achievement.check",
                "processed_at": datetime.now(timezone.utc),
            })
        except Exception:
            logger.info(f"Duplicate message {message_id}, skipped")
            return

        from src.services.achievements.models import AchievementDefinition
        from src.shared.database import create_db_session

        engine, session_maker = create_db_session("achievements_db")
        async with session_maker() as db:
            unlocked = await check_and_unlock(
                db,
                event_data["user_id"],
                event_data["event_type"],
                event_data,
            )

            for achievement_data in unlocked:
                await publish_message(
                    "achievement.unlocked",
                    {
                        "user_id": str(event_data["user_id"]),
                        "achievement_name": achievement_data["name"],
                        "achievement_description": achievement_data["description"],
                        "email": event_data.get("email"),
                    },
                )

            await db.commit()


@asynccontextmanager
async def lifespan(app):
    await connect_rabbitmq()
    await init_mongo_indexes()

    from src.services.auth.router import session_maker as auth_session
    from src.services.forum.router import session_maker as forum_session
    from src.services.lessons.router import session_maker as lessons_session

    relay_tasks = [
        asyncio.create_task(run_relay("auth", auth_session, "email.requested")),
        asyncio.create_task(run_relay("forum", forum_session, "thread.created")),
        asyncio.create_task(run_relay("lessons", lessons_session, "lesson.completed")),
    ]

    from src.shared.rabbitmq import consume_message

    consumer_tasks = [
        asyncio.create_task(consume_message("email.requested", consume_email_requested)),
        asyncio.create_task(consume_message("achievement.check", consume_achievement_events)),
    ]

    logger.info("All relay workers and consumers started")

    yield

    logger.info("Shutting down relay workers and consumers...")
    for task in relay_tasks + consumer_tasks:
        task.cancel()

    await close_rabbitmq()
    logger.info("Shutdown complete")
    