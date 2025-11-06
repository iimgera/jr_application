from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse

from src.apps.application.models import ApplicationAcademicDegree
from src.apps.application.schemas.application_academic_degree import ApplicationAcademicDegreeResponse, \
    ApplicationAcademicDegreeCreate, \
    ApplicationAcademicDegreeUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService
from src.services.pagination import PageSchema, PaginationService

router = APIRouter()


@router.get("/public/application_academic_degrees", tags=["Public ApplicationAcademicDegree API"],
            response_model=PageSchema[ApplicationAcademicDegreeResponse])
async def list_application_academic_degrees(page: int = 1, limit: int = 20, search: str = None,
                                            db: AsyncSession = Depends(get_db)):
    query = await BaseService(db, ApplicationAcademicDegree).get_all(search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get("/public/application_academic_degrees/{application_academic_degree_id}",
            tags=["Public ApplicationAcademicDegree API"],
            response_model=ApplicationAcademicDegreeResponse)
async def get_application_academic_degree(application_academic_degree_uuid: str, db: AsyncSession = Depends(get_db)):
    return await BaseService(db, ApplicationAcademicDegree).get_by_id(ApplicationAcademicDegree, application_academic_degree_uuid)


@router.post("/public/application_academic_degrees", tags=["Public ApplicationAcademicDegree API"],
             response_model=ApplicationAcademicDegreeResponse, status_code=status.HTTP_201_CREATED)
async def create_application_academic_degree(application_academic_degree: ApplicationAcademicDegreeCreate,
                                             db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationAcademicDegree).create_item(application_academic_degree)
    return JSONResponse(status_code=status.HTTP_201_CREATED, content={"message": "Application academic degree created"})


@router.patch("/public/application_academic_degrees/{application_academic_degree_id}",
              tags=["Public ApplicationAcademicDegree API"],
              response_model=ApplicationAcademicDegreeResponse)
async def update_application_academic_degree(application_academic_degree_uuid: str, application_academic_degree: ApplicationAcademicDegreeUpdate,
                                             db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationAcademicDegree).update_item(application_academic_degree_uuid, application_academic_degree)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Application academic degree updated"})


@router.delete("/public/application_academic_degrees/{application_academic_degree_id}",
               tags=["Public ApplicationAcademicDegree API"])
async def delete_application_academic_degree(application_academic_degree_uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationAcademicDegree).soft_delete(application_academic_degree_uuid)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT,
                        content={"message": "Application academic degree deleted"})
