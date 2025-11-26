import json

from fastapi import APIRouter, Depends, status, Response, Form
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.responses import JSONResponse
from src.apps.profile_template.models import Property
from src.apps.profile_template.schemas.property import PropertyResponse, PropertyCreate, PropertyUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService, ProfileService
from src.services.pagination import PageSchema, PaginationService
from src.services.rbac import candidate_only
from src.services.reference import ReferenceService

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
    paginated = await PaginationService(db, query, page, limit).paginate()

    refs = {
        "property_type_id": ("property_types", "property_type"),
    }

    await ReferenceService.enrich_with_references(paginated.get("results", []), refs)

    return paginated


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
    property_item = await service.get_by_id(property_uuid, validate_owner=True)
    result = property_item.__dict__

    refs = {
        "property_type_id": ("property_types", "property_type"),
    }

    await ReferenceService.enrich_item_with_references(result, refs)

    return result


@router.post(
    "/public/property",
    response_model=PropertyResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_property(
        data: str = Form(
            ...,
            description='JSON данные для Property. '
                        '{"property_type_id": 1,'
                        '"pin": "12345678901234",'
                        '"description": "text",'
                        '"additional_info": "text"}'
        ),
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    if not data:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"message": "Data is required"})

    try:
        property_data = PropertyCreate(**json.loads(data))

        await ReferenceService.validate_reference_ids({
            "property_types": property_data.property_type_id,
        })

        service = ProfileService(db, model=Property, user=user)
        property = await service.create_item(property_data)

        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={"uuid": property.uuid}
        )
    except Exception as e:
        await db.rollback()
        raise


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
    update_data = property_update.model_dump(exclude_unset=True)
    await ReferenceService.validate_reference_ids({
        "property_types": update_data.get("property_type_id"),
    })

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
