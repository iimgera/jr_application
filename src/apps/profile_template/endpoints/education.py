from typing import List
from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse
from src.apps.profile_template.models import Education
from src.apps.profile_template.schemas.education import EducationResponse, EducationCreate, \
    EducationUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService
from src.apps.attachment.service import FileService, parse_form
from src.services.pagination import PageSchema, PaginationService

router = APIRouter(tags=["Profile Education API"])


@router.get("/public/educations", response_model=PageSchema[EducationResponse])
async def list_educations(page: int = 1, limit: int = 20, search: str = None, db: AsyncSession = Depends(get_db)):
    query = await BaseService(db, Education).get_all(search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get("/public/educations/{education_uuid}", response_model=EducationResponse)
async def get_education(education_uuid: str, db: AsyncSession = Depends(get_db)):
    return await BaseService(db, Education).get_by_id(Education, education_uuid)


@router.post("/public/educations")
async def create_education(
        education: EducationCreate = Depends(parse_form(EducationCreate)),
        files: List[UploadFile] = File(None),
        db: AsyncSession = Depends(get_db)
):
    education_obj = await BaseService(db, Education).create_item(education)

    if files:
        file_service = FileService(db)
        await file_service.save_attachments(
            files=files,
            model_type="education",
            object_id=education_obj.uuid,
            user_id=education.user_id,
            attachment_type_id=1,
        )

    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content={"message": "Education created"},
    )


@router.patch("/public/educations/{education_uuid}")
async def update_education(education_uuid: str, education: EducationUpdate, db: AsyncSession = Depends(get_db)):
    await BaseService(db, Education).update_item(education_uuid, education)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Education updated"})


@router.delete("/public/educations/{education_uuid}")
async def delete_education(education_uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, Education).soft_delete(education_uuid)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content={"message": "Education deleted"})
