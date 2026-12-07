from fastapi import Depends, HTTPException, status
from jose import jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated
from src.config import settings
from src.shared.jwt_utils import decode_token


def get_current_user_factory(user_model, session_maker):

    async def get_current_user(
        authorization: str = Depends(lambda: None)
    ):
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated",
            )

        token = authorization.split(" ", 1)[1]
        payload = decode_token(token, settings.JWT_SECRET)
        if not payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token",
            )

        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
            )

        async with session_maker() as db:
            result = await db.execute(select(user_model).where(user_model.id == user_id))
            user = result.scalar_one_or_none()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
            )

        return user

    return get_current_user


#CurrentUser = Annotated[dict, Depends(get_current_user)]