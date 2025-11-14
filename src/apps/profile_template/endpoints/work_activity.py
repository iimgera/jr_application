from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.apps.profile_template.models import WorkActivity
from src.dependencies.database import get_db
from src.apps.profile_template.schemas.work_activity import (
    WorkActivityCreate,
    WorkActivityResponse,
    WorkActivityUpdate,
)
from src.services.base_service import BaseService
from fastapi.responses import JSONResponse, Response
from fastapi import status
from src.services.pagination import PaginationService, PageSchema
from src.services.reference import ReferenceService, _reference_dict_to_map

router = APIRouter(tags=["Profile WorkActivity API"])


@router.get("/public/work_activities", response_model=PageSchema[WorkActivityResponse])
async def list_work_activity(page: int = 1, limit: int = 20, search: str = None, db: AsyncSession = Depends(get_db)):
    query = await BaseService(db, WorkActivity).get_all(search, page=page, limit=limit)
    paginated = await PaginationService(db, query, page, limit).paginate()
    try:
        positions = await ReferenceService.get_reference_dict(name="position_types")
        positions_map = _reference_dict_to_map(positions)
    except HTTPException:
        positions_map = {}
    except Exception:
        positions_map = {}
    for item in paginated.get("results", []):
        pid = item.get("position_id")
        pos = positions_map.get(pid)
        item["position"] = pos
    return paginated




@router.get("/public/work_activities/{uuid}", response_model=WorkActivityResponse)
async def get_work_activity(uuid: str, db: AsyncSession = Depends(get_db)):
    return await BaseService(db, WorkActivity).get_by_id(WorkActivity, uuid)


@router.post("/public/work_activities")
async def create_work_activity(work_activity: WorkActivityCreate, db: AsyncSession = Depends(get_db)):
    await ReferenceService.get_reference_item("position_types", work_activity.position_id)
    await BaseService(db, WorkActivity).create_item(work_activity)
    return JSONResponse(status_code=status.HTTP_201_CREATED, content={"message": "WorkActivity created"})


@router.patch("/public/work_activities/{uuid}")
async def update_work_activity(uuid: str, work_activity: WorkActivityUpdate, db: AsyncSession = Depends(get_db)):
    await ReferenceService.get_reference_item("position_types", work_activity.position_id)
    await BaseService(db, WorkActivity).update_item(uuid, work_activity)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "WorkActivity updated"})


@router.delete("/public/work_activities/{uuid}")
async def delete_work_activity(uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, WorkActivity).soft_delete(uuid)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
