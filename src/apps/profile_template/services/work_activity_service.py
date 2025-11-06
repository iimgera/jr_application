from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from fastapi import HTTPException
from typing import List, Optional
from datetime import datetime, timezone

from src.apps.profile_template.models import WorkActivity
from src.apps.profile_template.schemas.work_activity import (
    WorkActivityCreate,
    WorkActivityUpdate,
)


class WorkActivityService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, uuid: str) -> Optional[WorkActivity]:
        result = await self.db.execute(select(WorkActivity).where(WorkActivity.uuid == uuid))
        return result.scalar_one_or_none()

    async def list(self, user_id: Optional[int] = None) -> List[WorkActivity]:
        query = select(WorkActivity)
        if user_id is not None:
            query = query.where(WorkActivity.user_id == user_id)
        result = await self.db.execute(query)
        # return a concrete list to satisfy type checkers
        return list(result.scalars())

    async def create(self, payload: WorkActivityCreate) -> WorkActivity:
        data = payload.model_dump()

        # normalize timezone-aware datetimes to naive UTC for DB columns declared timezone=False
        for k in ("start_date", "end_date"):
            v = data.get(k)
            if isinstance(v, datetime) and v.tzinfo is not None:
                data[k] = v.astimezone(timezone.utc).replace(tzinfo=None)

        item = WorkActivity(**data)
        self.db.add(item)
        try:
            await self.db.commit()
            await self.db.refresh(item)
            return item
        except Exception as e:
            await self.db.rollback()
            raise HTTPException(status_code=400, detail=str(e))

    async def update(self, uuid: str, payload: WorkActivityUpdate) -> WorkActivity:
        item = await self.get(uuid)
        if not item:
            raise HTTPException(status_code=404, detail="Not found")

        for k, v in payload.model_dump().items():
            if v is None:
                continue
            if k in ("start_date", "end_date") and isinstance(v, datetime) and v.tzinfo is not None:
                v = v.astimezone(timezone.utc).replace(tzinfo=None)
            setattr(item, k, v)

        self.db.add(item)
        try:
            await self.db.commit()
            await self.db.refresh(item)
            return item
        except Exception as e:
            await self.db.rollback()
            raise HTTPException(status_code=400, detail=str(e))

    async def delete(self, uuid: str) -> None:
        item = await self.get(uuid)
        if not item:
            raise HTTPException(status_code=404, detail="Not found")
        # soft delete
        item.soft_delete()
        self.db.add(item)
        try:
            await self.db.commit()
        except Exception as e:
            await self.db.rollback()
            raise HTTPException(status_code=400, detail=str(e))
