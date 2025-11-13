from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.responses import JSONResponse
from fastapi import status

from src.dependencies.database import get_db
from src.services.pagination import PageSchema, PaginationService
from src.services.base_service import BaseService
from src.apps.profile_template.models import Relative
from src.apps.profile_template.schemas.relative import (
    RelativeResponse,
    RelativeCreate,
    RelativeUpdate,
)
from src.services.reference import ReferenceService

router = APIRouter(tags=["Profile Relatives API"])


@router.get("/public/relatives", response_model=PageSchema[RelativeResponse])
async def list_relatives(page: int = 1, limit: int = 20, search: str = None, db: AsyncSession = Depends(get_db)):
    query = await BaseService(db, Relative).get_all(search, page=page, limit=limit)
    result = await PaginationService(db, query, page, limit).paginate()
    return result


@router.get("/public/relatives/{relative_uuid}", response_model=RelativeResponse)
async def get_relative(relative_uuid: str, db: AsyncSession = Depends(get_db)):
    return await BaseService(db, Relative).get_by_id(Relative, relative_uuid)


@router.post("/public/relatives")
async def create_relative(relative: RelativeCreate, db: AsyncSession = Depends(get_db)):
    await ReferenceService.get_reference_item("citizenships", relative.citizenship_id)
    await ReferenceService.get_reference_item("employment_types", relative.employment_type_id)
    await ReferenceService.get_reference_item("relationship_types", relative.relationship_type_id)
    await BaseService(db, Relative).create_item(relative)
    return JSONResponse(status_code=status.HTTP_201_CREATED, content={"message": "Relative created"})


@router.patch("/public/relatives/{relative_uuid}")
async def update_relative(relative_uuid: str, relative: RelativeUpdate, db: AsyncSession = Depends(get_db)):
    await ReferenceService.get_reference_item("citizenships", relative.citizenship_id)
    await ReferenceService.get_reference_item("employment_types", relative.employment_type_id)
    await ReferenceService.get_reference_item("relationship_types", relative.relationship_type_id)
    await BaseService(db, Relative).update_item(relative_uuid, relative)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Relative updated"})


@router.delete("/public/relatives/{relative_uuid}")
async def delete_relative(relative_uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, Relative).soft_delete(relative_uuid)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content={"message": "Relative deleted"})

