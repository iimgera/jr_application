from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from src.apps.profile_template.models import WorkActivity
from src.dependencies.database import get_db
from src.apps.profile_template.schemas.work_activity import (
    WorkActivityCreate,
    WorkActivityOut,
    WorkActivityUpdate,
)
from src.services.base_service import BaseService
from fastapi.responses import JSONResponse
from fastapi import status

from src.services.pagination import PaginationService

work_activity_router = APIRouter()


@work_activity_router.post("/public/work_activity", tags=["Profile WorkActivity API"])
async def create_work_activity(work_activity: WorkActivityCreate, db: AsyncSession = Depends(get_db)):
    await BaseService(db, WorkActivity).create_item(work_activity)
    return JSONResponse(status_code=status.HTTP_201_CREATED, content={"message": "WorkActivity created"})


@work_activity_router.get("/public/work_activity/{uuid}", response_model=WorkActivityOut, tags=["Profile WorkActivity API"])
async def get_work_activity(uuid: str, db: AsyncSession = Depends(get_db)):
    return await BaseService(db, WorkActivity).get_by_id(WorkActivity, uuid)


@work_activity_router.get("/public/work_activity", response_model=List[WorkActivityOut], tags=["Profile WorkActivity API"])
async def list_work_activity(page: int = 1, limit: int = 20, search: str = None, db: AsyncSession = Depends(get_db)):
    query = await BaseService(db, WorkActivity).get_all(search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@work_activity_router.put("/public/work_activity/{uuid}", response_model=WorkActivityOut, tags=["Profile WorkActivity API"])
async def update_work_activity(uuid: str, work_activity: WorkActivityUpdate, db: AsyncSession = Depends(get_db)):
    await BaseService(db, WorkActivity).update_item(uuid, work_activity)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Education updated"})


@work_activity_router.delete("/public/work_activity/{uuid}", tags=["Profile WorkActivity API"])
async def delete_work_activity(uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, WorkActivity).soft_delete(uuid)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content={"message": "Education deleted"})

