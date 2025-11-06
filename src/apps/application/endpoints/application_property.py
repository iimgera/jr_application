from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse

from src.apps.application.models import ApplicationProperty
from src.apps.application.schemas.application_property import ApplicationPropertyResponse, \
    ApplicationPropertyCreate, \
    ApplicationPropertyUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService
from src.services.pagination import PageSchema, PaginationService

router = APIRouter()


@router.get("/public/application_properties", tags=["Public ApplicationProperty API"],
            response_model=PageSchema[ApplicationPropertyResponse])
async def list_application_properties(page: int = 1, limit: int = 20, search: str = None,
                                      db: AsyncSession = Depends(get_db)):
    query = await BaseService(db, ApplicationProperty).get_all(search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get("/public/application_properties/{application_property_uuid}", tags=["Public ApplicationProperty API"],
            response_model=ApplicationPropertyResponse)
async def get_application_property(application_property_uuid: str, db: AsyncSession = Depends(get_db)):
    return await BaseService(db, ApplicationProperty).get_by_id(ApplicationProperty, application_property_uuid)


@router.post("/public/application_properties", tags=["Public ApplicationProperty API"],
             response_model=ApplicationPropertyResponse)
async def create_application_property(application_property: ApplicationPropertyCreate,
                                      db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationProperty).create_item(application_property)
    return JSONResponse(status_code=status.HTTP_201_CREATED, content=application_property)


@router.patch("/public/application_properties/{application_property_uuid}", tags=["Public ApplicationProperty API"])
async def update_application_property(application_property_uuid: str, application_property: ApplicationPropertyUpdate,
                                      db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationProperty).update_item(application_property_uuid, application_property)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Application property updated"})


@router.delete("/public/application_properties/{application_property_uuid}", tags=["Public ApplicationProperty API"])
async def delete_application_property(application_property_uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationProperty).soft_delete(application_property_uuid)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content={"message": "Application property deleted"})
