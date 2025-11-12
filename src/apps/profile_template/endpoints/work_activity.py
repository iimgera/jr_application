from typing import List

from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession

from src.apps.attachment.service import parse_form, FileService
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
from src.services.reference import ReferenceService

router = APIRouter(tags=["Profile WorkActivity API"])


@router.get("/public/work_activities", response_model=PageSchema[WorkActivityResponse])
async def list_work_activity(page: int = 1, limit: int = 20, search: str = None, db: AsyncSession = Depends(get_db)):
    query = await BaseService(db, WorkActivity).get_all(search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get("/public/work_activities/{uuid}", response_model=WorkActivityResponse)
async def get_work_activity(uuid: str, db: AsyncSession = Depends(get_db)):
    return await BaseService(db, WorkActivity).get_by_id(WorkActivity, uuid)


@router.post("/public/work_activities")
async def create_work_activity(
        work_activity: WorkActivityCreate = Depends(parse_form(WorkActivityCreate)),
        files: List[UploadFile] = File(None),
        db: AsyncSession = Depends(get_db)
):
    await ReferenceService.get_position(work_activity.position_id)
    work_activity_obj = await BaseService(db, WorkActivity).create_item(work_activity)

    if files:
        file_service = FileService(db)
        await file_service.save_attachments(
            files=files,
            model_type="work_activity",
            object_id=work_activity_obj.uuid,
            user_id=work_activity.user_id,
            attachment_type_id=1,
        )
    return JSONResponse(status_code=status.HTTP_201_CREATED, content={"message": "WorkActivity created"})


@router.patch("/public/work_activities/{uuid}")
async def update_work_activity(uuid: str, work_activity: WorkActivityUpdate, db: AsyncSession = Depends(get_db)):
    await ReferenceService.get_position(work_activity.position_id)
    await BaseService(db, WorkActivity).update_item(uuid, work_activity)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "WorkActivity updated"})


@router.delete("/public/work_activities/{uuid}")
async def delete_work_activity(uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, WorkActivity).soft_delete(uuid)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
