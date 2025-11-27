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
from src.services.reference import ReferenceService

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

    refs = {
        "position_id": ("position_types", "position"),
    }

    await ReferenceService.enrich_with_references(paginated.get("results", []), refs)

    return paginated


@router.get("/public/work_activities/{work_activity_uuid}", response_model=WorkActivityResponse)
async def get_work_activity(
    work_activity_uuid: str,
    user: dict = Depends(candidate_only),
    db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=WorkActivity, user=user)
    work_activity = await service.get_by_id(work_activity_uuid, validate_owner=True)
    result = work_activity.__dict__

    refs = {
        "position_id": ("position_types", "position"),
    }

    await ReferenceService.enrich_item_with_references(result, refs)

    return result


@router.post("/public/work_activities")
async def create_work_activity(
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
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db),
):
    if not data:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"message": "Data is required"})

    try:
        work_activity_data = WorkActivityCreate(**json.loads(data))

        await ReferenceService.validate_reference_ids({
            "position_types": work_activity_data.position_id,
        })

        service = ProfileService(db, model=WorkActivity, user=user)
        work_activity = await service.create_item(work_activity_data)

        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={"uuid": work_activity.uuid}
        )

    except Exception as e:
        await db.rollback()
        raise


@router.patch("/public/work_activities/{work_activity_uuid}")
async def update_work_activity(
    work_activity_uuid: str,
    work_activity: WorkActivityUpdate,
    user: dict = Depends(candidate_only),
    db: AsyncSession = Depends(get_db)
):
    update_data = work_activity.model_dump(exclude_unset=True)
    await ReferenceService.validate_reference_ids({
        "position_types": update_data.get("position_id"),
    })

    service = ProfileService(db, model=WorkActivity, user=user)
    await service.update_item(work_activity_uuid, work_activity)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "ok"})


@router.delete("/public/work_activities/{work_activity_uuid}")
async def delete_work_activity(
    work_activity_uuid: str,
    user: dict = Depends(candidate_only),
    db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=WorkActivity, user=user)
    await service.soft_delete(work_activity_uuid)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
