import json
import secrets
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import random
from src.shared.redis_client import redis_client
from src.shared.outbox import Outbox
from src.shared.jwt_utils import create_access_token, create_refresh_token
from src.services.auth.models import User
from src.services.auth.schemas import RegisterRequest, LoginRequest

ph = PasswordHasher()


async def register_user(db: AsyncSession, data: RegisterRequest) -> dict:
    result = await db.execute(select(User).where(User.username == data.username))
    if result.scalar_one_or_none():
        raise ValueError("Username already taken")

    result = await db.execute(select(User).where(User.email == data.email))
    if result.scalar_one_or_none():
        raise ValueError("Email already registered")

    password_hash = ph.hash(data.password)

    user = User(
        username=data.username,
        email=data.email,
        display_name=data.display_name,
        password_hash=password_hash,
        birth_date=data.birth_date,
    )
    db.add(user)
    await db.flush()

    code = str(random.randint(100000, 999999))
    await redis_client.setex(f"verify_code:{data.email}", 600, code)

    event_payload = {
        "type": "verification_code",
        "email": data.email,
        "params": {"code": code, "username": data.username},
    }
    outbox_event = Outbox(
        event_type="email.requested",
        aggregate_type="User",
        aggregate_id=str(user.id),
        payload=json.dumps(event_payload),
    )
    db.add(outbox_event)

    return {"user_id": str(user.id), "message": "Verification code sent"}


async def verify_code(db: AsyncSession, email: str, code: str) -> dict:
    stored_code = await redis_client.get(f"verify_code:{email}")
    if not stored_code or stored_code != code:
        raise ValueError("Invalid or expired code")

    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        raise ValueError("User not found")

    user.is_verified = True
    await db.flush()

    await redis_client.delete(f"verify_code:{email}")

    event_payload = {
        "type": "user_verified",
        "email": user.email,
        "params": {"username": user.username},
    }
    outbox_event = Outbox(
        event_type="user.verified",
        aggregate_type="User",
        aggregate_id=str(user.id),
        payload=json.dumps(event_payload),
    )
    db.add(outbox_event)

    access_token = create_access_token({"sub": str(user.id), "role": user.role})
    refresh_token = create_refresh_token({"sub": str(user.id)})

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": user,
    }


async def login_user(db: AsyncSession, data: LoginRequest) -> dict:
    result = await db.execute(select(User).where(User.username == data.username))
    user = result.scalar_one_or_none()

    if not user:
        raise ValueError("Invalid credentials")

    try:
        ph.verify(user.password_hash, data.password)
    except VerifyMismatchError:
        raise ValueError("Invalid credentials")

    if not user.is_verified:
        raise ValueError("Email not verified")

    access_token = create_access_token({"sub": str(user.id), "role": user.role})
    refresh_token = create_refresh_token({"sub": str(user.id)})

    event_payload = {
        "type": "login_success",
        "email": user.email,
        "params": {"username": user.username},
    }
    outbox_event = Outbox(
        event_type="email.requested",
        aggregate_type="User",
        aggregate_id=str(user.id),
        payload=json.dumps(event_payload),
    )
    db.add(outbox_event)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": user,
    }


async def recover_username(db: AsyncSession, email: str) -> list[str]:
    result = await db.execute(select(User.username).where(User.email == email))
    username = result.scalar_one_or_none()
    return [username] if username else []
