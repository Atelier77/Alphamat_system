from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select
from uuid import UUID
from src.shared.jwt_utils import decode_access_token

security = HTTPBearer(auto_error=False)


def get_current_user_factory(user_model, module, attr_name="session_maker"):
    async def get_current_user(
        credentials: HTTPAuthorizationCredentials | None = Depends(security),
    ):
        if credentials is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated — Authorization header missing",
                headers={"WWW-Authenticate": "Bearer"},
            )

        token = credentials.credentials
        payload = decode_access_token(token)
        
        if not payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token",
                headers={"WWW-Authenticate": "Bearer"},
            )

        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
            )

        session_maker = getattr(module, attr_name)
        async with session_maker() as db:
            result = await db.execute(
                select(user_model).where(user_model.id == UUID(user_id))
            )
            user = result.scalar_one_or_none()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
            )

        return user

    return get_current_user


#CurrentUser = Annotated[dict, Depends(get_current_user)]