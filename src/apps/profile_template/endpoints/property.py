from typing import List
from fastapi.responses import JSONResponse
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.apps.attachment.service import parse_form
from src.apps.profile_template.models import Property
from src.apps.profile_template.schemas.property import PropertyResponse, PropertyCreate, PropertyUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService
from src.services.pagination import PageSchema, PaginationService


router = APIRouter(tags=['Profile Property API'])


@router.get(
    "/public/property",
    response_model=PageSchema[PropertyResponse]
)
async def list_property(
        page: int = 1,
        limit: int = 20,
        search: str = None,
        db: AsyncSession = Depends(get_db)
):
    query = await BaseService(db, Property).get_all(search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get(
    "/public/property/{property_uuid}",
    response_model=PropertyResponse
)
async def get_property(
        property_uuid: str,
        db: AsyncSession = Depends(get_db)
):
    return await BaseService(db, Property).get_by_id(Property, property_uuid)


@router.post(
    "/public/property",
    response_model=PropertyResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_property(
        property: PropertyCreate,
        db: AsyncSession = Depends(get_db)
):
    property_obj = await BaseService(db, Property).create_item(property)

    return property_obj


@router.patch(
    "/public/property/{property_uuid}",
    response_model=PropertyResponse,
    status_code=status.HTTP_200_OK,
)
async def update_property(
        property_uuid: str,
        property:PropertyUpdate,
        db: AsyncSession = Depends(get_db)
):
    property_obj = await BaseService(db, Property).update_item(property_uuid, property)
    return property_obj

@router.delete(
    "/public/property/{property_uuid}",
)
async def delete_property(
        property_uuid: str,
        db: AsyncSession = Depends(get_db)
):
    await BaseService(db, Property).soft_delete(property_uuid)
    return JSONResponse(
        status_code=status.HTTP_204_NO_CONTENT,
        content={"message": "property deleted"})
