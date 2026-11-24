import uuid
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from src.models.user import User
from src.api.repositories.core import DatabaseManager
from src.utils import generate_id


class UserRepo(DatabaseManager):
    def __init__(self, session: AsyncSession):
        super().__init__(session, User)

    async def get_by_username(self, username: str) -> Optional[User]:
        result = await super().get_by_field("username", username.lower())
        return result

    async def get_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        result = await super().get_by_id(user_id)
        return result

    async def create(self, username: str, display_name: str, password_hash: str) -> Optional[User]:
        try:
            result = await super().create(id=generate_id(), username=username.lower(), display_name=display_name, password_hash=password_hash)
            return result
        
        except IntegrityError:
            return None
    