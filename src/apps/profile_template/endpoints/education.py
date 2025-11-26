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
from src.services.reference import ReferenceService, _reference_dict_to_map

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

    import asyncio
    async def _fetch_ref(name: str):
        try:
            return await ReferenceService.get_reference_dict(name=name)
        except Exception:
            return None

    tasks = {field: asyncio.create_task(_fetch_ref(name)) for field, (name, _) in refs.items()}
    await asyncio.gather(*tasks.values())

    maps = {}
    for field, task in tasks.items():
        reference_dict = task.result()
        maps[field] = _reference_dict_to_map(reference_dict) if reference_dict else {}

    for item in paginated.get("results", []):
        for field, (_name, out_key) in refs.items():
            pid = item.get(field)
            ref_map = maps.get(field, {})
            pos = ref_map.get(pid)
            if pos is None:
                try:
                    pos = ref_map.get(str(pid))
                except Exception:
                    pos = None
            item[out_key] = pos

    return paginated


@router.get("/public/educations/{education_uuid}", response_model=EducationResponse)
async def get_education(
        education_uuid: str,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=Education, user=user)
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


@router.patch("/public/educations/{education_uuid}", response_model=EducationResponse)
async def update_education(
        education_uuid: str,
        education: EducationUpdate,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=Education, user=user)
    return await service.update_item(education_uuid, education)


@router.delete("/public/educations/{education_uuid}")
async def delete_education(
        education_uuid: str,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=Education, user=user)
    await service.soft_delete(education_uuid)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Education deleted successfully"})
