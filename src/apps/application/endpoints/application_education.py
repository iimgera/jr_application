import json
from typing import Optional, List
from fastapi import APIRouter, Depends, Form, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse

from src.apps.application.models import ApplicationEducation
from src.apps.application.schemas.application_education import ApplicationEducationResponse, ApplicationEducationCreate, \
    ApplicationEducationUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService, ApplicationChildService
from src.services.pagination import PageSchema, PaginationService
from src.services.rbac import candidate_only

router = APIRouter()


@router.get(
    "/public/application_educations", tags=["Public ApplicationEducation API"],
    response_model=PageSchema[ApplicationEducationResponse]
)
async def list_application_educations(
        application_uuid: str,
        page: int = 1,
        limit: int = 20,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ApplicationChildService(db=db, model=ApplicationEducation, user=user)
    query = await service.get_all_by_application(
        application_uuid=application_uuid,
        validate_owner=True
    )
    return await PaginationService(db, query, page, limit).paginate()


@router.get(
    "/public/application_educations/{application_education_uuid}",
    tags=["Public ApplicationEducation API"],
    response_model=ApplicationEducationResponse
)
async def get_application_education(
        application_education_uuid: str,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ApplicationChildService(db=db, model=ApplicationEducation, user=user)
    return await service.get_by_id(application_education_uuid, validate_owner=True)


@router.post(
    "/public/application_educations/{application_uuid}",
    tags=["Public ApplicationEducation API"],
    status_code=status.HTTP_201_CREATED
)
async def create_application_education(
        application_uuid: str,
        data: str = Form(
            ...,
            description='JSON данные для ApplicationEducation '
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
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db),
):
    if not data:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"message": "Data is required"})

    service = ApplicationChildService(db=db, model=ApplicationEducation, user=user)
    education = ApplicationEducationCreate(**json.loads(data))
    education_obj = await service.create_item(education, application_uuid=application_uuid)
    if files:
        await service.save_attachments(education_obj, "application_education", files)
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content={
            "uuid": education_obj.uuid
        }
    )


@router.patch("/public/application_educations/{application_educations_uuid}", tags=["Public ApplicationEducation API"],
              response_model=ApplicationEducationResponse)
async def update_application_education(
        application_educations_uuid: str,
        application_education: ApplicationEducationUpdate,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ApplicationChildService(db, model=ApplicationEducation, user=user)
    return await service.update_item(application_educations_uuid, application_education)


@router.delete("/public/application_educations/{application_education_uuid}", tags=["Public ApplicationEducation API"])
async def delete_application_education(application_education_uuid: str, user: dict = Depends(candidate_only),
                                       db: AsyncSession = Depends(get_db)):
    service = ApplicationChildService(db, model=ApplicationEducation, user=user)
    await service.soft_delete(application_education_uuid)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT,
                        content={"message": "ApplicationEducation deleted successfully"})
