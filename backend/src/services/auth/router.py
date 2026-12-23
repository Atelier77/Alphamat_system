from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.shared.database import create_db_session
from src.shared.deps import get_current_user_factory
from src.services.auth.schemas import (RegisterRequest, LoginRequest, VerifyCodeRequest, TokenResponse, UserOut, RecoveryRequest, RecoveryResponse)
from src.services.auth.models import User
from src.services.auth import service
from src.config import settings
import sys


engine, session_maker = create_db_session("auth_db")

get_current_user = get_current_user_factory(User, sys.modules[__name__])

router = APIRouter(prefix="/api/auth", tags=["Auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(data: RegisterRequest):
    try:
        async with session_maker() as db:
            result = await service.register_user(db, data)
            await db.commit()
            return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/verify")
async def verify(data: VerifyCodeRequest) -> TokenResponse:
    try:
        async with session_maker() as db:
            result = await service.verify_code(db, data.email, data.code)
            await db.commit()
            return TokenResponse(
                access_token=result["access_token"],
                refresh_token=result["refresh_token"],
            )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/login")
async def login(data: LoginRequest) -> TokenResponse:
    try:
        async with session_maker() as db:
            result = await service.login_user(db, data)
            await db.commit()
            return TokenResponse(
                access_token=result["access_token"],
                refresh_token=result["refresh_token"],
            )
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))


@router.post("/recovery/username", response_model=RecoveryResponse)
async def recover_username(data: RecoveryRequest):
    async with session_maker() as db:
        usernames = await service.recover_username(db, data.email)
        return RecoveryResponse(users=usernames)


@router.get("/me", response_model=UserOut)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.post("/refresh")
async def refresh_token(refresh_token: str):
    from src.shared.jwt_utils import decode_token, create_access_token
    
    payload = decode_token(refresh_token, settings.JWT_REFRESH_SECRET)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token payload")
    
    async with session_maker() as db:
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    new_access_token = create_access_token({"sub": str(user.id), "role": user.role})
    return {"access_token": new_access_token, "token_type": "bearer"}
