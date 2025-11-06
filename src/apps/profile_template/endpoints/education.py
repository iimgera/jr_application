from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse

from src.apps.profile_template.models import Education
from src.apps.profile_template.schemas.education import EducationResponse, EducationCreate, \
    EducationUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService
from src.services.pagination import PageSchema, PaginationService

router = APIRouter()


@router.get("/public/educations", tags=["Profile Education API"],
            response_model=PageSchema[EducationResponse])
async def list_educations(page: int = 1, limit: int = 20, search: str = None,
                          db: AsyncSession = Depends(get_db)):
    query = await BaseService(db, Education).get_all(search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get("/public/educations/{education_uuid}", tags=["Profile Education API"],
            response_model=EducationResponse)
async def get_education(education_uuid: str, db: AsyncSession = Depends(get_db)):
    return await BaseService(db, Education).get_by_id(Education, education_uuid)


@router.post("/public/educations", tags=["Profile Education API"])
async def create_education(education: EducationCreate,
                           db: AsyncSession = Depends(get_db)):
    await BaseService(db, Education).create_item(education)
    return JSONResponse(status_code=status.HTTP_201_CREATED, content={"message": "Education created"})


@router.patch("/public/educations/{education_uuid}", tags=["Profile Education API"])
async def update_education(education_uuid: str,
                           education: EducationUpdate,
                           db: AsyncSession = Depends(get_db)):
    await BaseService(db, Education).update_item(education_uuid, education)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Education updated"})


@router.delete("/public/educations/{education_uuid}", tags=["Profile Education API"])
async def delete_education(education_uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, Education).soft_delete(education_uuid)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content={"message": "Education deleted"})
