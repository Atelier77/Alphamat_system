from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.shared.database import create_db_session, get_db
from src.services.auth.schemas import (
    RegisterRequest, LoginRequest, VerifyCodeRequest,
    TokenResponse, UserOut, RecoveryRequest, RecoveryResponse,
)
from src.services.auth import service

engine, session_maker = create_db_session("auth_db")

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
async def get_me(
    current_user: UserOut = Depends(lambda: None)
):
    raise HTTPException(status_code=501, detail="Not implemented yet")
