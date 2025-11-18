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
from src.services.base_service import BaseService, ProfileService
from src.apps.attachment.service import FileService
from src.services.pagination import PageSchema, PaginationService
from src.services.rbac import candidate_only

router = APIRouter(tags=["Profile Education API"])


def get_education_service(
        db: AsyncSession = Depends(get_db),
        user: dict = Depends(candidate_only)
) -> ProfileService:
    """
    Dependency для получения сервиса с автоматической инъекцией user_id
    """
    return ProfileService(
        db=db,
        model=Education,
        user_id=int(user.get("user_id"))
    )


@router.get("/public/educations", response_model=PageSchema[EducationResponse])
async def list_educations(
        page: int = 1,
        limit: int = 20,
        search: str = None,
        university_id: Optional[int] = None,
        specialization_id: Optional[int] = None,
        study_form_id: Optional[int] = None,
        degree_id: Optional[int] = None,
        country_id: Optional[int] = None,
        city_id: Optional[int] = None,
        service: ProfileService = Depends(get_education_service),
        db: AsyncSession = Depends(get_db)
):
    query = await service.get_all(
        search=search,
        page=page,
        limit=limit,
        university_id=university_id,
        specialization_id=specialization_id,
        study_form_id=study_form_id,
        degree_id=degree_id,
        country_id=country_id,
        city_id=city_id
    )
    return await PaginationService(db, query, page, limit).paginate()


@router.get("/public/educations/{education_uuid}", response_model=EducationResponse)
async def get_education(
        education_uuid: str,
        service: ProfileService = Depends(get_education_service)
):
    return await service.get_by_id(education_uuid, validate_owner=True)


@router.post("/public/educations")
async def create_education(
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
        service: ProfileService = Depends(get_education_service),
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db),
):
    if not data:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"message": "Data is required"})

    try:
        education_data = EducationCreate(**json.loads(data))
        education = await service.create_item(education_data)

        if files:
            file_service = FileService(db, user.get("token"))
            await file_service.save_attachments(
                files=files,
                model_type="education",
                user_id=int(user.get("user_id")),
                object_id=education.uuid,
                attachment_type_id=1,
            )

        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={"uuid": education.uuid}
        )

    except Exception as e:
        await db.rollback()
        raise


@router.patch("/public/educations/{education_uuid}", response_model=EducationResponse)
async def update_education(
        education_uuid: str,
        education: EducationUpdate,
        service: ProfileService = Depends(get_education_service)
):
    return await service.update_item(education_uuid, education)


@router.delete("/public/educations/{education_uuid}")
async def delete_education(
        education_uuid: str,
        service: ProfileService = Depends(get_education_service)
):
    await service.soft_delete(education_uuid)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Education deleted successfully"})
