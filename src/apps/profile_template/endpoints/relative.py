import json
from typing import Optional, List
from fastapi import APIRouter, Depends, Form, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.responses import JSONResponse
from fastapi import status
from sqlalchemy import or_

from src.apps.attachment.service import FileService
from src.dependencies.database import get_db
from src.services.pagination import PageSchema, PaginationService
from src.services.base_service import BaseService, ProfileService
from src.apps.profile_template.models import Relative
from src.apps.profile_template.schemas.relative import (
    RelativeResponse,
    RelativeCreate,
    RelativeUpdate,
)
from src.services.rbac import candidate_only
from src.services.reference import ReferenceService

router = APIRouter(tags=["Profile Relatives API"])


@router.get("/public/relatives", response_model=PageSchema[RelativeResponse])
async def list_relatives(
    page: int = 1,
    limit: int = 20,
    search: str = None,
    citizenship_id: int = None,
    employment_type_id: int = None,
    relationship_type_id: int = None,
    user: dict = Depends(candidate_only),
    db: AsyncSession = Depends(get_db),
):
    # Используем ProfileService для автоматической фильтрации по user_id текущего пользователя
    service = ProfileService(db, model=Relative, user=user)
    query = await service.get_all(
        search=search,
        page=page,
        limit=limit,
        citizenship_id=citizenship_id,
        employment_type_id=employment_type_id,
        relationship_type_id=relationship_type_id
    )

    paginated = await PaginationService(db, query, page, limit).paginate()

    refs = {
        "gender_id": ("genders", "gender"),
        "citizenship_id": ("citizenships", "citizenship"),
        "employment_type_id": ("employment_types", "employment_type"),
        "relationship_type_id": ("relationship_types", "relationship_type"),
    }

    await ReferenceService.enrich_with_references(paginated.get("results", []), refs)

    return paginated


@router.get("/public/relatives/{relative_uuid}", response_model=RelativeResponse)
async def get_relative(
    relative_uuid: str,
    user: dict = Depends(candidate_only),
    db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=Relative, user=user)
    relative = await service.get_by_id(relative_uuid, validate_owner=True)
    result = relative.__dict__

    refs = {
        # "gender": ("genders", "gender"),
        "citizenship_id": ("citizenships", "citizenship"),
        "employment_type_id": ("employment_types", "employment_type"),
        "relationship_type_id": ("relationship_types", "relationship_type"),
    }

    await ReferenceService.enrich_item_with_references(result, refs)

    return result


@router.post("/public/relatives")
async def create_relative(
        data: str = Form(
            ...,
            description='JSON данные для Relative. '
                        '{"citizenship_id": 1,'
                        '"gender_id": 1,'
                        '"employment_type_id": 1,'
                        '"relationship_type_id": 1,'
                        '"pin": "12345678901234",'
                        '"first_name": "text",'
                        '"second_name": "text",'
                        '"last_name": "text",'
                        '"full_name": "text",'
                        '"additional_info": "text"}'
        ),
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    if not data:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"message": "Data is required"})

    try:
        relative_data = RelativeCreate(**json.loads(data))

        await ReferenceService.validate_reference_ids({
            "citizenships": relative_data.citizenship_id,
            # "gender": relative_data.gender_id,
            "employment_types": relative_data.employment_type_id,
            "relationship_types": relative_data.relationship_type_id,
        })

        service = ProfileService(db, model=Relative, user=user)
        relative = await service.create_item(relative_data)

        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={"uuid": relative.uuid}
        )
    except Exception as e:
        await db.rollback()
        raise


@router.patch("/public/relatives/{relative_uuid}")
async def update_relative(
    relative_uuid: str,
    relative: RelativeUpdate,
    user: dict = Depends(candidate_only),
    db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=Relative, user=user)

    update_data = relative.model_dump(exclude_unset=True)
    await ReferenceService.validate_reference_ids({
        # "genders": update_data.get("gender_id"),
        "citizenships": update_data.get("citizenship_id"),
        "employment_types": update_data.get("employment_type_id"),
        "relationship_types": update_data.get("relationship_type_id"),
    })

    await service.update_item(relative_uuid, relative)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "ok"})


@router.delete("/public/relatives/{relative_uuid}")
async def delete_relative(
    relative_uuid: str,
    user: dict = Depends(candidate_only),
    db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=Relative, user=user)
    await service.soft_delete(relative_uuid)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Relative deleted successfully"})
