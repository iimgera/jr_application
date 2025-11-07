from typing import Type, Any
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from src.database.base import Base
from sqlalchemy.inspection import inspect
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import IntegrityError


class BaseService:
    def __init__(self, db: AsyncSession, model: Type[Base] = None):
        self.db = db
        self.model = model

    async def get_by_id(self, model: Type[Base], item_uuid: str):
        obj = await self.db.get(model, item_uuid)
        if not obj:
            raise HTTPException(status_code=404, detail=f"{model.__name__} not found")
        return obj

    async def get_all(self, search: str = None, **filters):
        query = select(self.model).where(self.model.is_active)

        mapper = inspect(self.model)
        for rel in mapper.relationships:
            query = query.options(selectinload(getattr(self.model, rel.key)))

        for field, value in filters.items():
            if value is not None and hasattr(self.model, field):
                query = query.where(getattr(self.model, field) == value)

        if search and hasattr(self.model, "name_ru"):
            query = query.where(
                self.model.text_ky.ilike(f"%{search}%") |
                self.model.text_ru.ilike(f"%{search}%")
            )
        return query.order_by(self.model.created_at.desc())

    async def create_item(self, data: Any):
        obj = self.model(**data.model_dump())
        self.db.add(obj)

        try:
            await self.db.commit()
            await self.db.refresh(obj)
        except Exception as e:
            await self.db.rollback()
            raise HTTPException(status_code=400, detail=f"{self.model.__name__} error {e}")

    async def update_item(self, item_uuid: str, data: Any):
        obj = await self.db.get(self.model, item_uuid)
        if not obj:
            raise HTTPException(status_code=404, detail=f"{self.model.__name__} not found")

        update_data = data.model_dump(exclude_unset=True)

        if not update_data:
            raise HTTPException(status_code=400, detail="No data provided for update")

        for key, value in update_data.items():
            if hasattr(obj, key):
                setattr(obj, key, value)

        try:
            await self.db.commit()
            await self.db.refresh(obj)
        except Exception as e:
            await self.db.rollback()
            raise HTTPException(status_code=400, detail=f"{self.model.__name__} error {e}")

        return obj

    async def soft_delete(self, item_uuid: str):
        obj = await self.get_by_id(self.model, item_uuid)
        obj.is_active = False
        await self.db.commit()
        await self.db.refresh(obj)
        return obj
