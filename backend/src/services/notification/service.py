import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo.errors import DuplicateKeyError
from datetime import datetime, timezone

from src.config import settings


EMAIL_TEMPLATES = {
    "verification_code": {
        "subject": "Код подтверждения AlphaMat",
        "body": "Ваш код подтверждения: {code}",
    },
    "login_success": {
        "subject": "Новый вход в аккаунт",
        "body": "Здравствуйте, {username}! В ваш аккаунт выполнен вход.",
    },
    "password_reset": {
        "subject": "Сброс пароля AlphaMat",
        "body": "Перейдите по ссылке для сброса пароля: {reset_link}",
    },
}


async def send_email(email: str, email_type: str, params: dict) -> bool:
    template = EMAIL_TEMPLATES.get(email_type)
    if not template:
        return False

    subject = template["subject"]
    body = template["body"].format(**params)

    msg = MIMEMultipart()
    msg["From"] = settings.SMTP_USER
    msg["To"] = email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain", "utf-8"))

    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
        return True
    except Exception as e:
        print(f"Failed to send email to {email}: {e}")
        return False


async def process_email_requested(
    db: AsyncIOMotorDatabase, message_id: str, event_data: dict
) -> bool:
    try:
        await db.inbox.insert_one({
            "message_id": message_id,
            "event_type": "email.requested",
            "processed_at": datetime.now(timezone.utc),
        })
    except DuplicateKeyError:
        return False

    email = event_data.get("email")
    email_type = event_data.get("type")
    params = event_data.get("params", {})

    if not email or not email_type:
        return False

    success = await send_email(email, email_type, params)

    await db.notifications.insert_one({
        "user_id": None,  # TODO: связать с user_id
        "type": email_type,
        "title": EMAIL_TEMPLATES.get(email_type, {}).get("subject", ""),
        "body": EMAIL_TEMPLATES.get(email_type, {}).get("body", "").format(**params),
        "is_read": False,
        "created_at": datetime.now(timezone.utc),
    })

    return success


async def process_achievement_unlocked(db: AsyncIOMotorDatabase, message_id: str, event_data: dict) -> bool:
    try:
        await db.inbox.insert_one({
            "message_id": message_id,
            "event_type": "achievement.unlocked",
            "processed_at": datetime.now(timezone.utc),
        })
    except DuplicateKeyError:
        return False

    user_id = event_data.get("user_id")
    achievement_name = event_data.get("achievement_name", "")

    await db.notifications.insert_one({
        "user_id": user_id,
        "type": "achievement",
        "title": "Новое достижение!",
        "body": f"Вы получили достижение: {achievement_name}",
        "is_read": False,
        "created_at": datetime.now(timezone.utc),
    })

    return True
