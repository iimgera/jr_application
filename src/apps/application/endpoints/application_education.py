from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse

from src.apps.application.models import ApplicationEducation
from src.apps.application.schemas.application_education import ApplicationEducationResponse, ApplicationEducationCreate, \
    ApplicationEducationUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService
from src.services.pagination import PageSchema, PaginationService

router = APIRouter()


@router.get("/public/application_educations", tags=["Public ApplicationEducation API"],
            response_model=PageSchema[ApplicationEducationResponse])
async def list_application_educations(page: int = 1, limit: int = 20, search: str = None,
                                      db: AsyncSession = Depends(get_db)):
    query = await BaseService(db, ApplicationEducation).get_all(search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get("/public/application_educations/{application_education_uuid}", tags=["Public ApplicationEducation API"],
            response_model=ApplicationEducationResponse)
async def get_application_education(application_education_uuid: str, db: AsyncSession = Depends(get_db)):
    return await BaseService(db, ApplicationEducation).get_by_id(ApplicationEducation, application_education_uuid)


@router.post("/public/application_educations", tags=["Public ApplicationEducation API"])
async def create_application_education(application_education: ApplicationEducationCreate,
                                       db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationEducation).create_item(application_education)
    return JSONResponse(status_code=status.HTTP_201_CREATED, content={"message": "Application education created"})


@router.patch("/public/application_educations/{application_education_uuid}", tags=["Public ApplicationEducation API"])
async def update_application_education(application_education_uuid: str,
                                       application_education: ApplicationEducationUpdate,
                                       db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationEducation).update_item(application_education_uuid, application_education)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Application education updated"})


@router.delete("/public/application_educations/{application_education_uuid}", tags=["Public ApplicationEducation API"])
async def delete_application_education(application_education_uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationEducation).soft_delete(application_education_uuid)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content={"message": "Application education deleted"})
