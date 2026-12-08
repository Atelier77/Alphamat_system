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
        "html": """
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <h1 style="color: #2563eb;">AlphaMat</h1>
            <h2>Код подтверждения</h2>
            <p>Здравствуйте, <strong>{username}</strong>!</p>
            <p>Ваш код подтверждения:</p>
            <div style="background: #f3f4f6; padding: 20px; text-align: center; font-size: 32px; font-weight: bold; letter-spacing: 8px; border-radius: 8px; margin: 20px 0;">
                {code}
            </div>
            <p style="color: #6b7280; font-size: 14px;">Код действителен 10 минут.</p>
            <p style="color: #6b7280; font-size: 14px;">Если вы не регистрировались, проигнорируйте это письмо.</p>
        </div>
        """,
    },
    "login_success": {
        "subject": "Новый вход в аккаунт",
        "html": """
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <h1 style="color: #2563eb;">AlphaMat</h1>
            <h2>Вход в аккаунт</h2>
            <p>Здравствуйте, <strong>{username}</strong>!</p>
            <p>В ваш аккаунт был выполнен вход.</p>
            <div style="background: #f3f4f6; padding: 15px; border-radius: 8px; margin: 20px 0;">
                <p><strong>Время:</strong> {time}</p>
                <p><strong>Устройство:</strong> {device}</p>
                <p><strong>IP:</strong> {ip}</p>
            </div>
            <p style="color: #6b7280; font-size: 14px;">Если это были не вы, срочно смените пароль!</p>
        </div>
        """,
    },
    "password_reset": {
        "subject": "Сброс пароля AlphaMat",
        "html": """
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <h1 style="color: #2563eb;">AlphaMat</h1>
            <h2>Сброс пароля</h2>
            <p>Вы запросили сброс пароля.</p>
            <p>Перейдите по ссылке ниже:</p>
            <a href="{reset_link}" style="display: inline-block; background: #2563eb; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; margin: 20px 0;">
                Сбросить пароль
            </a>
            <p style="color: #6b7280; font-size: 14px;">Ссылка действительна 1 час.</p>
            <p style="color: #6b7280; font-size: 14px;">Если вы не запрашивали сброс, проигнорируйте это письмо.</p>
        </div>
        """,
    },
    "achievement_unlocked": {
        "subject": "Новое достижение!",
        "html": """
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <h1 style="color: #2563eb;">AlphaMat</h1>
            <h2>Поздравляем!</h2>
            <p>Вы получили достижение: <strong>{achievement_name}</strong></p>
            <p style="color: #6b7280;">{achievement_description}</p>
            <a href="{profile_link}" style="display: inline-block; background: #2563eb; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; margin: 20px 0;">
                Посмотреть профиль
            </a>
        </div>
        """,
    },
}


async def send_email(email: str, email_type: str, params: dict) -> bool:
    template = EMAIL_TEMPLATES.get(email_type)
    if not template:
        print(f"Unknown email type: {email_type}")
        return False

    subject = template["subject"]
    html_body = template["html"].format(**params)

    msg = MIMEMultipart("alternative")
    msg["From"] = settings.SMTP_USER
    msg["To"] = email
    msg["Subject"] = subject
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
        print(f"Email sent to {email} (type: {email_type})")
        return True
    except Exception as e:
        print(f"Failed to send email to {email}: {e}")
        return False


async def process_email_requested(db: AsyncIOMotorDatabase, message_id: str, event_data: dict) -> bool:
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

    if email_type == "login_success":
        params.setdefault("time", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"))
        params.setdefault("device", "Unknown")
        params.setdefault("ip", "Unknown")

    success = await send_email(email, email_type, params)

    template = EMAIL_TEMPLATES.get(email_type, {})
    await db.notifications.insert_one({
        "email": email,
        "type": email_type,
        "title": template.get("subject", ""),
        "body": params,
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
    achievement_description = event_data.get("achievement_description", "")
    email = event_data.get("email")

    await db.notifications.insert_one({
        "user_id": user_id,
        "type": "achievement",
        "title": "Новое достижение!",
        "body": f"Вы получили достижение: {achievement_name}",
        "is_read": False,
        "created_at": datetime.now(timezone.utc),
    })

    if email:
        await send_email(
            email,
            "achievement_unlocked",
            {
                "achievement_name": achievement_name,
                "achievement_description": achievement_description,
                "profile_link": "http://localhost:80/profile",
            },
        )

    return True
