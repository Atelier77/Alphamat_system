from src.api.repositories.user_repo import UserRepo
from sqlalchemy.ext.asyncio import AsyncSession

class Repository():
    def __init__(self, session: AsyncSession):
        self.users = UserRepo(session)
        