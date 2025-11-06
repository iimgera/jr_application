from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from src.dependencies.database import get_db
from src.apps.profile_template.services.work_activity_service import WorkActivityService
from src.apps.profile_template.schemas.work_activity import (
    WorkActivityCreate,
    WorkActivityOut,
    WorkActivityUpdate,
)

work_activity_router = APIRouter()


@work_activity_router.post("/public/work_activity", response_model=WorkActivityOut, tags=["Public API"])
async def create_work_activity(payload: WorkActivityCreate, db: AsyncSession = Depends(get_db)):
    service = WorkActivityService(db)
    return await service.create(payload)


@work_activity_router.get("/public/work_activity/{uuid}", response_model=WorkActivityOut, tags=["Public API"])
async def get_work_activity(uuid: str, db: AsyncSession = Depends(get_db)):
    service = WorkActivityService(db)
    item = await service.get(uuid)
    if not item:
        raise HTTPException(status_code=404, detail="Not found")
    return item


@work_activity_router.get("/public/work_activity", response_model=List[WorkActivityOut], tags=["Public API"])
async def list_work_activity(user_id: Optional[int] = None, db: AsyncSession = Depends(get_db)):
    service = WorkActivityService(db)
    return await service.list(user_id)


@work_activity_router.put("/public/work_activity/{uuid}", response_model=WorkActivityOut, tags=["Public API"])
async def update_work_activity(uuid: str, payload: WorkActivityUpdate, db: AsyncSession = Depends(get_db)):
    service = WorkActivityService(db)
    return await service.update(uuid, payload)


@work_activity_router.delete("/public/work_activity/{uuid}", tags=["Public API"])
async def delete_work_activity(uuid: str, db: AsyncSession = Depends(get_db)):
    service = WorkActivityService(db)
    await service.delete(uuid)
    return {"detail": "deleted"}

