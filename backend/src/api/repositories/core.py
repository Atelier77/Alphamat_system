from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.engine import Result
from typing import List, Optional, Any, Type, TypeVar
from sqlalchemy.exc import IntegrityError
import logging
import uuid

logger = logging.getLogger(__name__)
ModelType = TypeVar("ModelType")


class DatabaseManager:
    def __init__(self, session: AsyncSession, model: Type[ModelType]):
        self.session = session
        self.model = model

    async def execute_query(self, query) -> Result:
        return await self.session.execute(query)

    async def get_all(self) -> List[ModelType]:
        result = await self.session.execute(select(self.model))
        return result.scalars().all()

    async def get_by_id(self, record_id: uuid.UUID) -> Optional[ModelType]:
        result = await self.session.execute(select(self.model).where(self.model.id == record_id))
        return result.scalar_one_or_none()

    async def create(self, **data) -> ModelType:
        try:
            instance = self.model(**data)
            self.session.add(instance)
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error creating record in {self.model.__name__}: {e}")
            raise

        try:
            await self.session.commit()
            await self.session.refresh(instance)
            return instance
        except IntegrityError:
            await self.session.rollback()
            logger.error(f"Error: field value already exist")
            raise

    async def bulk_create(self, data_list: List[dict]) -> List[ModelType]:
        try:
            instances = [self.model(**data) for data in data_list]
            self.session.add_all(instances)
            await self.session.commit()

            for instance in instances:
                await self.session.refresh(instance)

            return instances
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error bulk creating records in {self.model.__name__}: {e}")
            raise

    async def update_by_id(self, record_id: uuid.UUID, **data) -> Optional[ModelType]:
        try:
            instance = await self.get_by_id(self.model, record_id)
            if instance:
                for key, value in data.items():
                    setattr(instance, key, value)
                await self.session.commit()
                await self.session.refresh(instance)
            return instance
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error updating record in {self.model.__name__}: {e}")
            raise

    async def delete_by_id(self, record_id: uuid.UUID) -> bool:
        try:
            instance = await self.get_by_id(self.model, record_id)
            if instance:
                await self.session.delete(instance)
                await self.session.commit()
                return True
            return False
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error deleting record in {self.model.__name__}: {e}")
            raise

    async def get_by_field(self, field_name: str, value: Any) -> Optional[ModelType]:
        result = await self.session.execute(select(self.model).where(getattr(self.model, field_name) == value))
        return result.scalar_one_or_none()

    async def delete_by_field(self, field_name: str, value: Any) -> bool:
        try:
            instance = await self.get_by_field(field_name, value)
            if instance:
                await self.session.delete(instance)
                await self.session.commit()
                return True
            return False
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error deleting record in {self.model.__name__}: {e}")
            raise

    async def update_by_field(self, field_name: str, value: Any, **data) -> Optional[ModelType]:
        try:
            instance = await self.get_by_field(field_name, value)
            if instance:
                for key, value in data.items():
                    setattr(instance, key, value)
                await self.session.commit()
                await self.session.refresh(instance)
            return instance
        except Exception as e:
            self.session.rollback()
            logger.error(f"Error in updating record in {self.model.__name__}: {e}")
            raise

    async def get_many_by_field(self, field_name: str, value: Any) -> List[ModelType]:
        result = await self.session.execute(select(self.model).where(getattr(self.model, field_name) == value))
        return result.scalars().all()

    async def exists(self, record_id: int) -> bool:
        instance = await self.get_by_id(self.model, record_id)
        return instance is not None

    async def count(self) -> int:
        result = await self.session.execute(select(self.model))
        return len(result.scalars().all())
