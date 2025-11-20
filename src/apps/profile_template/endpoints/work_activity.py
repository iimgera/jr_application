import json
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import or_, and_
from datetime import date

from src.apps.attachment.service import FileService
from src.apps.profile_template.models import WorkActivity
from src.dependencies.database import get_db
from src.apps.profile_template.schemas.work_activity import (
    WorkActivityCreate,
    WorkActivityResponse,
    WorkActivityUpdate,
)
from src.services.base_service import BaseService, ProfileService
from fastapi.responses import JSONResponse, Response
from fastapi import status
from src.services.pagination import PaginationService, PageSchema
from src.services.rbac import candidate_only
from src.services.reference import ReferenceService, _reference_dict_to_map

router = APIRouter(tags=["Profile WorkActivity API"])


@router.get("/public/work_activities", response_model=PageSchema[WorkActivityResponse])
async def list_work_activity(
    page: int = 1,
    limit: int = 20,
    search: str | None = None,
    position_id: int | None = None,
    actual_work: bool | None = None,
    organization_name: str | None = None,
    department_name: str | None = None,
    start_date_from: date | None = None,
    start_date_to: date | None = None,
    end_date_from: date | None = None,
    end_date_to: date | None = None,
    user: dict = Depends(candidate_only),
    db: AsyncSession = Depends(get_db),
):
    # Используем ProfileService для автоматической фильтрации по user_id текущего пользователя
    service = ProfileService(db, model=WorkActivity, user=user)
    query = await service.get_all(None, page=page, limit=limit)
    if position_id is not None:
        query = query.where(WorkActivity.position_id == position_id)
    if actual_work is not None:
        query = query.where(WorkActivity.actual_work == actual_work)

    if organization_name:
        query = query.where(WorkActivity.organization_name.ilike(f"%{organization_name}%"))
    if department_name:
        query = query.where(WorkActivity.department_name.ilike(f"%{department_name}%"))

    if search:
        query = query.where(
            or_(
                WorkActivity.organization_name.ilike(f"%{search}%"),
                WorkActivity.department_name.ilike(f"%{search}%"),
            )
        )

    if start_date_from is not None:
        query = query.where(WorkActivity.start_date >= start_date_from)
    if start_date_to is not None:
        query = query.where(WorkActivity.start_date <= start_date_to)
    if end_date_from is not None:
        query = query.where(WorkActivity.end_date >= end_date_from)
    if end_date_to is not None:
        query = query.where(WorkActivity.end_date <= end_date_to)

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
async def get_work_activity(
    uuid: str,
    user: dict = Depends(candidate_only),
    db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=WorkActivity, user=user)
    return await service.get_by_id(uuid, validate_owner=True)


@router.post("/public/work_activities")
async def create_work_activity(
        user: dict = Depends(candidate_only),
        data: str = Form(
            ...,
            description='JSON данные для WorkActivity '
                        '{"position_id": 1,'
                        '"organization_name": "string",'
                        '"department_name": "string",'
                        '"start_date": "2022-01-01",'
                        '"end_date": "2022-12-31",'
                        '"actual_work": false}'
        ),
        files: Optional[List[UploadFile]] = File(None),
        db: AsyncSession = Depends(get_db),
):
    if not data:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"message": "Data is required"})

    try:
        work_activity_data = WorkActivityCreate(**json.loads(data))
        service = ProfileService(db, model=WorkActivity, user=user)
        work_activity = await service.create_item(work_activity_data)

        if files:
            file_service = FileService(db, user.get("token"))
            await file_service.save_attachments(
                files=files,
                model_type="work_activity",
                user_id=int(user.get("id")),
                object_id=work_activity.uuid,
                attachment_type_id=1,
            )
    except Exception as e:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"message": str(e)})
    return JSONResponse(status_code=status.HTTP_201_CREATED, content={"uuid": work_activity.uuid})


@router.patch("/public/work_activities/{uuid}")
async def update_work_activity(
    uuid: str,
    work_activity: WorkActivityUpdate,
    user: dict = Depends(candidate_only),
    db: AsyncSession = Depends(get_db)
):
    await ReferenceService.get_reference_item("position_types", work_activity.position_id)
    service = ProfileService(db, model=WorkActivity, user=user)
    await service.update_item(uuid, work_activity)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "WorkActivity updated"})


@router.delete("/public/work_activities/{uuid}")
async def delete_work_activity(
    uuid: str,
    user: dict = Depends(candidate_only),
    db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=WorkActivity, user=user)
    await service.soft_delete(uuid)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
