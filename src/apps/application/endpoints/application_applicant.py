from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse

from src.apps.application.models import ApplicationApplicant
from src.apps.application.schemas.application_applicant import ApplicationApplicantResponse, ApplicationApplicantCreate, \
    ApplicationApplicantUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService
from src.services.pagination import PageSchema, PaginationService

router = APIRouter()


@router.get("/public/application_applicants", tags=["Public ApplicationApplicant API"],
            response_model=PageSchema[ApplicationApplicantResponse])
async def list_application_applicants(page: int = 1, limit: int = 20, search: str = None,
                                      db: AsyncSession = Depends(get_db)):
    query = await BaseService(db, ApplicationApplicant).get_all(search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get("/public/application_applicants/{application_applicant_uuid}", tags=["Public ApplicationApplicant API"],
            response_model=ApplicationApplicantResponse)
async def get_application_applicant(application_applicant_uuid: str, db: AsyncSession = Depends(get_db)):
    return await BaseService(db, ApplicationApplicant).get_by_id(ApplicationApplicant, application_applicant_uuid)


@router.post("/public/application_applicants", tags=["Public ApplicationApplicant API"])
async def create_application_applicant(application_applicant: ApplicationApplicantCreate,
                                       db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationApplicant).create_item(application_applicant)
    return JSONResponse(status_code=status.HTTP_201_CREATED, content={"message": "Application applicant created"})


@router.patch("/public/application_applicants/{application_applicant_uuid}", tags=["Public ApplicationApplicant API"])
async def update_application_applicant(application_applicant_uuid: str,
                                       application_applicant: ApplicationApplicantUpdate,
                                       db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationApplicant).update_item(application_applicant_uuid, application_applicant)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Application applicant updated"})


@router.delete("/public/application_applicants/{application_applicant_uuid}", tags=["Public ApplicationApplicant API"])
async def delete_application_applicant(application_applicant_uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationApplicant).soft_delete(application_applicant_uuid)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content={"message": "Application applicant deleted"})
