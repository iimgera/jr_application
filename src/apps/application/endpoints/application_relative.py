from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse

from src.apps.application.models import ApplicationRelative
from src.apps.application.schemas.application_relative import ApplicationRelativeResponse, \
    ApplicationRelativeCreate, \
    ApplicationRelativeUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService
from src.services.pagination import PageSchema, PaginationService

router = APIRouter()


@router.get("/public/application_relatives", tags=["Public ApplicationRelative API"])
async def list_application_relatives(page: int = 1, limit: int = 20, search: str = None,
                                     db: AsyncSession = Depends(get_db)):
    query = await BaseService(db, ApplicationRelative).get_all(search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get("/public/application_relatives/{application_relative_uuid}", tags=["Public ApplicationRelative API"],
            response_model=ApplicationRelativeResponse)
async def get_application_relative(application_relative_uuid: str, db: AsyncSession = Depends(get_db)):
    return await BaseService(db, ApplicationRelative).get_by_id(ApplicationRelative, application_relative_uuid)


@router.post("/public/application_relatives", tags=["Public ApplicationRelative API"])
async def create_application_relative(application_relative: ApplicationRelativeCreate,
                                      db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationRelative).create_item(application_relative)
    return JSONResponse(status_code=status.HTTP_201_CREATED, content={"message": "Application relative created"})


@router.patch("/public/application_relatives/{application_relative_uuid}", tags=["Public ApplicationRelative API"])
async def update_application_relative(application_relative_uuid: str, application_relative: ApplicationRelativeUpdate,
                                      db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationRelative).update_item(application_relative_uuid, application_relative)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Application relative updated"})


@router.delete("/public/application_relatives/{application_relative_uuid}", tags=["Public ApplicationRelative API"])
async def delete_application_relative(application_relative_uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationRelative).soft_delete(application_relative_uuid)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content={"message": "Application relative deleted"})
