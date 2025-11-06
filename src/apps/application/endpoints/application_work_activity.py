from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse

from src.apps.application.models import ApplicationWorkActivity
from src.apps.application.schemas.application_work_activity import ApplicationWorkActivityResponse, \
    ApplicationWorkActivityCreate, \
    ApplicationWorkActivityUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService
from src.services.pagination import PageSchema, PaginationService

router = APIRouter()


@router.get("/public/application_work_activities", tags=["Public ApplicationWorkActivity API"],
            response_model=PageSchema[ApplicationWorkActivityResponse])
async def list_application_work_activities(page: int = 1, limit: int = 20, search: str = None,
                                           db: AsyncSession = Depends(get_db)):
    query = await BaseService(db, ApplicationWorkActivity).get_all(search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get("/public/application_work_activities/{application_work_activity_uuid}",
            tags=["Public ApplicationWorkActivity API"],
            response_model=ApplicationWorkActivityResponse)
async def get_application_work_activity(application_work_activity_uuid: str, db: AsyncSession = Depends(get_db)):
    return await BaseService(db, ApplicationWorkActivity).get_by_id(ApplicationWorkActivity,
                                                                    application_work_activity_uuid)


@router.post("/public/application_work_activities", tags=["Public ApplicationWorkActivity API"])
async def create_application_work_activity(application_work_activity: ApplicationWorkActivityCreate,
                                           db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationWorkActivity).create_item(application_work_activity)
    return JSONResponse(status_code=status.HTTP_201_CREATED, content={"message": "Application work activity created"})


@router.patch("/public/application_work_activities/{application_work_activity_uuid}",
              tags=["Public ApplicationWorkActivity API"])
async def update_application_work_activity(application_work_activity_uuid: str,
                                           application_work_activity: ApplicationWorkActivityUpdate,
                                           db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationWorkActivity).update_item(application_work_activity_uuid,
                                                               application_work_activity)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Application work activity updated"})


@router.delete("/public/application_work_activities/{application_work_activity_uuid}",
               tags=["Public ApplicationWorkActivity API"])
async def delete_application_work_activity(application_work_activity_uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationWorkActivity).soft_delete(application_work_activity_uuid)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT,
                        content={"message": "Application work activity deleted"})
