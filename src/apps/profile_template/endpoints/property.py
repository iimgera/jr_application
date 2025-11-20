from fastapi import APIRouter, Depends, status, Response
from sqlalchemy.ext.asyncio import AsyncSession

from src.apps.profile_template.models import Property
from src.apps.profile_template.schemas.property import PropertyResponse, PropertyCreate, PropertyUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService, ProfileService
from src.services.pagination import PageSchema, PaginationService
from src.services.rbac import candidate_only

router = APIRouter(tags=['Profile Property API'])


@router.get(
    "/public/property",
    response_model=PageSchema[PropertyResponse]
)
async def list_property(
    page: int = 1,
    limit: int = 20,
    search: str = None,
    user: dict = Depends(candidate_only),
    db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=Property, user=user)
    query = await service.get_all(search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get(
    "/public/property/{property_uuid}",
    response_model=PropertyResponse
)
async def get_property(
    property_uuid: str,
    user: dict = Depends(candidate_only),
    db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=Property, user=user)
    return await service.get_by_id(property_uuid, validate_owner=True)


@router.post(
    "/public/property",
    response_model=PropertyResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_property(
        property_create: PropertyCreate,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db=db, model=Property, user=user)
    return await service.create_item(property_create)


@router.patch(
    "/public/property/{property_uuid}",
    response_model=PropertyResponse,
    status_code=status.HTTP_200_OK,
)
async def update_property(
    property_uuid: str,
    property_update: PropertyUpdate,
    user: dict = Depends(candidate_only),
    db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=Property, user=user)
    return await service.update_item(property_uuid, property_update)

@router.delete(
    "/public/property/{property_uuid}",
)
async def delete_property(
    property_uuid: str,
    user: dict = Depends(candidate_only),
    db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=Property, user=user)
    await service.soft_delete(property_uuid)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
