import json
from typing import Optional, List
from fastapi import APIRouter, Depends, Form, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.responses import JSONResponse
from fastapi import status
from sqlalchemy import or_

from src.apps.attachment.service import FileService
from src.apps.profile_template.endpoints.work_activity import _reference_dict_to_map
from src.dependencies.database import get_db
from src.services.pagination import PageSchema, PaginationService
from src.services.base_service import BaseService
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
    user_id: int = None,
    citizenship_id: int = None,
    employment_type_id: int = None,
    relationship_type_id: int = None,
    pin: str = None,
    full_name: str = None,
    first_name: str = None,
    last_name: str = None,
    db: AsyncSession = Depends(get_db),
):
    query = await BaseService(db, Relative).get_all(None, page=page, limit=limit)

    if user_id is not None:
        query = query.where(Relative.user_id == user_id)
    if citizenship_id is not None:
        query = query.where(Relative.citizenship_id == citizenship_id)
    if employment_type_id is not None:
        query = query.where(Relative.employment_type_id == employment_type_id)
    if relationship_type_id is not None:
        query = query.where(Relative.relationship_type_id == relationship_type_id)
    if pin:
        query = query.where(Relative.pin == pin)

    if full_name:
        query = query.where(Relative.full_name.ilike(f"%{full_name}%"))
    if first_name:
        query = query.where(Relative.first_name.ilike(f"%{first_name}%"))
    if last_name:
        query = query.where(Relative.last_name.ilike(f"%{last_name}%"))

    if search:
        query = query.where(
            or_(
                Relative.full_name.ilike(f"%{search}%"),
                Relative.first_name.ilike(f"%{search}%"),
                Relative.last_name.ilike(f"%{search}%"),
                Relative.pin.ilike(f"%{search}%"),
            )
        )

    paginated = await PaginationService(db, query, page, limit).paginate()

    refs = {
        "citizenship_id": ("citizenships", "citizenships"),
        "employment_type_id": ("employment_types", "employment_type"),
        "relationship_type_id": ("relationship_types", "relationship_type"),
    }

    import asyncio
    async def _fetch_ref(name: str):
        try:
            return await ReferenceService.get_reference_dict(name=name)
        except Exception:
            return None

    tasks = {field: asyncio.create_task(_fetch_ref(name)) for field, (name, _) in refs.items()}
    await asyncio.gather(*tasks.values())

    maps = {}
    for field, task in tasks.items():
        reference_dict = task.result()
        maps[field] = _reference_dict_to_map(reference_dict) if reference_dict else {}

    for item in paginated.get("results", []):
        for field, (_name, out_key) in refs.items():
            pid = item.get(field)
            ref_map = maps.get(field, {})
            pos = ref_map.get(pid)
            if pos is None:
                try:
                    pos = ref_map.get(str(pid))
                except Exception:
                    pos = None
            item[out_key] = pos

    return paginated


@router.get("/public/relatives/{relative_uuid}", response_model=RelativeResponse)
async def get_relative(relative_uuid: str, db: AsyncSession = Depends(get_db)):
    return await BaseService(db, Relative).get_by_id(Relative, relative_uuid)


@router.post("/public/relatives")
async def create_relative(
        user: dict = Depends(candidate_only),
        data: str= Form(
            ...,
            description='JSON данные для Relative '
                        '{"user_id": 1, '
                        '"first_name": "John", '
                        '"second_name": "M.", '
                        '"last_name": "Doe", '
                        '"full_name": "John Doe", '
                        '"pin": "1234567890", '
                        '"citizenship_id": 1, '
                        '"gender_id": 1, '
                        '"employment_type_id": 1, '
                        '"relationship_type_id": 1, '
                        '"additional_info": "text"}'
        ),
        files: Optional[List[UploadFile]] = File(None),
        db: AsyncSession = Depends(get_db),
):
    if not data:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"message": "Data is required"})
    try:
        relative_data = RelativeCreate(**json.loads(data))
        if relative_data.citizenship_id:
            await ReferenceService.get_reference_item("citizenships", relative_data.citizenship_id)
        if relative_data.employment_type_id:
            await ReferenceService.get_reference_item("employment_types", relative_data.employment_type_id)
        if relative_data.relationship_type_id:
            await ReferenceService.get_reference_item("relationship_types", relative_data.relationship_type_id)
        relative = await BaseService(db, Relative).create_item(relative_data)

        if files:
            file_service = FileService(db, user.get("token"))
            await file_service.save_attachments(
                files=files,
                model_type="relative",
                user_id=int(user.get("user_id")),
                object_id=relative.uuid,
                attachment_type_id=1,
            )
    except Exception as e:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"message": str(e)})
    return JSONResponse(status_code=status.HTTP_201_CREATED, content={"uuid": relative.uuid})


@router.patch("/public/relatives/{relative_uuid}")
async def update_relative(relative_uuid: str, relative: RelativeUpdate, db: AsyncSession = Depends(get_db)):
    update_data = relative.model_dump(exclude_unset=True)
    if update_data.get("citizenship_id"):
        await ReferenceService.get_reference_item("citizenships", update_data.get("citizenship_id"))
    if update_data.get("employment_type_id"):
        await ReferenceService.get_reference_item("employment_types", update_data.get("employment_type_id"))
    if update_data.get("relationship_type_id"):
        await ReferenceService.get_reference_item("relationship_types", update_data.get("relationship_type_id"))

    await BaseService(db, Relative).update_item(relative_uuid, relative)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Relative updated"})


@router.delete("/public/relatives/{relative_uuid}")
async def delete_relative(relative_uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, Relative).soft_delete(relative_uuid)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content={"message": "Relative deleted"})
