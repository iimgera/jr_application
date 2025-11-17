import json
from typing import List, Optional
from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse
from src.apps.profile_template.models import Education
from src.apps.profile_template.schemas.education import EducationResponse, EducationCreate, \
    EducationUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService
from src.apps.attachment.service import FileService
from src.services.pagination import PageSchema, PaginationService
from src.services.rbac import candidate_only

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
        user: dict = Depends(candidate_only),
        data: str = Form(
            ...,
            description='JSON данные для Education '
                        '{"university_id": 1,'
                        '"specialization_id": 1,'
                        '"study_form_id": 1,'
                        '"degree_id": 1,'
                        '"country_id": 1,'
                        '"city_id": 1,'
                        '"start_date": "2022-01-01",'
                        '"end_date": "2022-12-31",'
                        '"additional_info": "text"}'
        ),
        files: Optional[List[UploadFile]] = File(None),
        db: AsyncSession = Depends(get_db),
):
    if not data:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"message": "Data is required"})

    try:
        education_data = EducationCreate(**json.loads(data))
        education = await BaseService(db, Education).create_item(education_data)

        if files:
            file_service = FileService(db, user.get("token"))
            await file_service.save_attachments(
                files=files,
                model_type="education",
                user_id=int(user.get("user_id")),
                object_id=education.uuid,
                attachment_type_id=1,
            )
    except Exception as e:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"message": str(e)})
    return JSONResponse(status_code=status.HTTP_201_CREATED, content={"uuid": education.uuid})


@router.patch("/public/educations/{education_uuid}")
async def update_education(education_uuid: str, education: EducationUpdate, db: AsyncSession = Depends(get_db)):
    await BaseService(db, Education).update_item(education_uuid, education)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Education updated"})


@router.delete("/public/educations/{education_uuid}")
async def delete_education(education_uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, Education).soft_delete(education_uuid)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content={"message": "Education deleted"})
