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
from src.services.reference import ReferenceService

router = APIRouter(tags=["Profile Education API"])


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
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=Education, user=user)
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


@router.get("/public/educations/{education_uuid}", response_model=EducationResponse)
async def get_education(
        education_uuid: str,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=Education, user=user)
    education = await service.get_by_id(education_uuid, validate_owner=True)
    result = education.__dict__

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
        copy_of_diploma: Optional[UploadFile] = File(None),
        archive_report_from_university: Optional[UploadFile] = File(None),
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db),
):
    if not data:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"message": "Data is required"})

    try:
        service = ProfileService(db=db, model=Education, user=user)
        education_data = EducationCreate(**json.loads(data))

        await ReferenceService.validate_reference_ids({
            "universities": education_data.university_id,
            "specializations": education_data.specialization_id,
            "study_forms": education_data.study_form_id,
            "education_degrees": education_data.degree_id,
            "countries": education_data.country_id,
            "cities": education_data.city_id,
        })

        education = await service.create_item(education_data)

        file_service = FileService(db, user.get("token"))
        if copy_of_diploma:
            await file_service.save_attachment(
                file=copy_of_diploma,
                model_type="education",
                user_id=int(user.get("id")),
                object_id=education.uuid,
                attachment_type="copy_of_diploma"
            )

        if archive_report_from_university:
            await file_service.save_attachment(
                file=archive_report_from_university,
                model_type="education",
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


@router.patch("/public/educations/{education_uuid}")
async def update_education(
        education_uuid: str,
        education: EducationUpdate,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=Education, user=user)

    update_data = education.model_dump(exclude_unset=True)
    await ReferenceService.validate_reference_ids({
        "universities": update_data.get("university_id"),
        "specializations": update_data.get("specialization_id"),
        "study_forms": update_data.get("study_form_id"),
        "education_degrees": update_data.get("degree_id"),
        "countries": update_data.get("country_id"),
        "cities": update_data.get("city_id"),
    })

    await service.update_item(education_uuid, education)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "ok"})


@router.delete("/public/educations/{education_uuid}")
async def delete_education(
        education_uuid: str,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=Education, user=user)
    await service.soft_delete(education_uuid)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Education deleted successfully"})
