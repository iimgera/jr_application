import json
from typing import Optional, List
from fastapi import APIRouter, Depends, Form, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse, Response

from src.apps.application.models import ApplicationEducation
from src.apps.application.schemas.application_education import ApplicationEducationResponse, ApplicationEducationCreate, \
    ApplicationEducationUpdate
from src.apps.attachment.service import FileService
from src.dependencies.database import get_db
from src.services.base_service import BaseService, ApplicationChildService
from src.services.pagination import PageSchema, PaginationService
from src.services.rbac import candidate_only
from src.services.reference import ReferenceService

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
    paginated = await PaginationService(db, query, page, limit).paginate()

    refs = {
        "university_id": ("universities", "university"),
        "specialization_id": ("specializations", "specialization"),
        "study_form_id": ("study_forms", "study_form"),
        "degree_id": ("education_degrees", "degree"),
        "country_id": ("countries", "country"),
        "city_id": ("cities", "city"),
    }

    await ReferenceService.enrich_with_references(paginated.get("results", []), refs)

    return paginated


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
    application_education = await service.get_by_id(application_education_uuid, validate_owner=True)
    result = application_education.__dict__

    refs = {
        "university_id": ("universities", "university"),
        "specialization_id": ("specializations", "specialization"),
        "study_form_id": ("study_forms", "study_form"),
        "degree_id": ("education_degrees", "degree"),
        "country_id": ("countries", "country"),
        "city_id": ("cities", "city"),
    }

    await ReferenceService.enrich_item_with_references(result, refs)

    return result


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
        copy_of_diploma: Optional[UploadFile] = File(None),
        archive_report_from_university: Optional[UploadFile] = File(None),
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db),
):
    if not data:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"message": "Data is required"})

    try:
        service = ApplicationChildService(db=db, model=ApplicationEducation, user=user)
        education_data = ApplicationEducationCreate(**json.loads(data))

        await ReferenceService.validate_reference_ids({
            "universities": education_data.university_id,
            "specializations": education_data.specialization_id,
            "study_forms": education_data.study_form_id,
            "education_degrees": education_data.degree_id,
            "countries": education_data.country_id,
            "cities": education_data.city_id,
        })

        education = await service.create_item(education_data, application_uuid=application_uuid)

        file_service = FileService(db, user.get("token"))
        if copy_of_diploma:
            await file_service.save_attachment(
                file=copy_of_diploma,
                model_type="application_education",
                user_id=int(user.get("id")),
                object_id=education.uuid,
                attachment_type="copy_of_diploma"
            )

        if archive_report_from_university:
            await file_service.save_attachment(
                file=archive_report_from_university,
                model_type="application_education",
                user_id=int(user.get("id")),
                object_id=education.uuid,
                attachment_type="archive_report_from_university"
            )

        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={"uuid": education.uuid}
        )

    except Exception as e:
        await db.rollback()
        raise


@router.patch("/public/application_educations/{application_education_uuid}", tags=["Public ApplicationEducation API"])
async def update_application_education(
        application_education_uuid: str,
        application_education: ApplicationEducationUpdate,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ApplicationChildService(db, model=ApplicationEducation, user=user)

    update_data = application_education.model_dump(exclude_unset=True)
    await ReferenceService.validate_reference_ids({
        "universities": update_data.get("university_id"),
        "specializations": update_data.get("specialization_id"),
        "study_forms": update_data.get("study_form_id"),
        "education_degrees": update_data.get("degree_id"),
        "countries": update_data.get("country_id"),
        "cities": update_data.get("city_id"),
    })

    await service.update_item(application_education_uuid, application_education)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "ok"})


@router.delete("/public/application_educations/{application_education_uuid}", tags=["Public ApplicationEducation API"])
async def delete_application_education(
        application_education_uuid: str,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ApplicationChildService(db, model=ApplicationEducation, user=user)
    await service.soft_delete(application_education_uuid)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
