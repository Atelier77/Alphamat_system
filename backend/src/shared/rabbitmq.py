import json
import uuid
import aio_pika
from src.config import settings

connection = None
channel = None


async def connect_rabbitmq():
    global connection, channel
    import asyncio
    
    max_retries = 15
    for attempt in range(max_retries):
        try:
            connection = await aio_pika.connect_robust(settings.get_rabbitmq_url())
            channel = await connection.channel()
            await channel.set_qos(prefetch_count=3)
            print("RabbitMQ connected successfully")
            return
        except Exception as e:
            print(f"RabbitMQ attempt {attempt + 1}/{max_retries}: {e}")
            if attempt < max_retries - 1:
                await asyncio.sleep(2)
            else:
                print("RabbitMQ connection failed")
                raise


async def close_rabbitmq():
    if connection:
        await connection.close()


async def publish_message(queue_name: str, message: dict, message_id: str | None = None) -> str:
    global channel
    if not channel:
        await connect_rabbitmq()

    if not message_id:
        message_id = str(uuid.uuid4())

    queue = await channel.declare_queue(queue_name, durable=True)
    await channel.default_exchange.publish(
        aio_pika.Message(
            body=json.dumps(message).encode(),
            message_id=message_id,
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        ),
        routing_key=queue.name,
    )
    return message_id


async def consume_message(queue_name: str, callback):
    global channel
    if not channel:
        await connect_rabbitmq()

    queue = await channel.declare_queue(queue_name, durable=True)
    await queue.consume(callback)
    