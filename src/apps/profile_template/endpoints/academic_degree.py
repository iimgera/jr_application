import json
from typing import List, Optional
from fastapi.responses import JSONResponse
from fastapi import APIRouter, Depends, status, UploadFile, File, Form, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import ValidationError

from src.apps.attachment.service import FileService
from src.apps.profile_template.models import AcademicDegree
from src.apps.profile_template.schemas.academic_degree import AcademicDegreeResponse, AcademicDegreeCreate, AcademicDegreeUpdate
from src.dependencies.database import get_db
from src.services.base_service import ProfileService
from src.services.pagination import PageSchema, PaginationService
from src.services.rbac import candidate_only


router = APIRouter(tags=['Profile AcademicDegree API'])


def get_academic_degree_service(
        db: AsyncSession = Depends(get_db),
        user: dict = Depends(candidate_only)
) -> ProfileService:
    return ProfileService(
        db=db,
        model=AcademicDegree,
        user=user
    )


@router.get(
    "/public/academic_degrees",
    response_model=PageSchema[AcademicDegreeResponse]
)
async def list_academic_degrees(
        page: int = 1,
        limit: int = 20,
        search: str = None,
        service: ProfileService = Depends(get_academic_degree_service),
        db: AsyncSession = Depends(get_db)
):
    query = await service.get_all(search=search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get(
    "/public/academic_degrees/{academic_degree_uuid}",
    response_model=AcademicDegreeResponse
)
async def get_academic_degree(
        academic_degree_uuid: str,
        service: ProfileService = Depends(get_academic_degree_service)
):
    return await service.get_by_id(academic_degree_uuid, validate_owner=True)


@router.post("/public/academic_degrees")
async def create_academic_degree(
        data: str = Form(
            ...,
            description='JSON данные для AcademicDegree '
                        '{"qualification_degree_id": 1,'
                        '"topic": "text",'
                        '"issued_by": "text",'
                        '"date": "2022-01-01",'
                        '"country_id": 1,'
                        '"city_id": 1,'
                        '"additional_info": "text"}'
        ),
        copy_of_academic_degree: Optional[UploadFile] = File(None),
        service: ProfileService = Depends(get_academic_degree_service),
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db),
):
    if not data:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"message": "Data is required"})

    try:
        parsed_data = json.loads(data)
    except json.JSONDecodeError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid JSON format: {str(e)}"
        )

    try:
        academic_degree_data = AcademicDegreeCreate(**parsed_data)
    except ValidationError as e:
        errors = []
        for err in e.errors():
            loc = err.get("loc", ())
            field = loc[0] if loc else "unknown"
            errors.append({"field": field, "message": err.get("msg", "")})
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"errors": errors}
        )

    try:
        academic_degree = await service.create_item(academic_degree_data)

        file_service = FileService(db, user.get("token"))
        if copy_of_academic_degree:
            await file_service.save_attachment(
                file=copy_of_academic_degree,
                model_type="academic_degree",
                user_id=int(user.get("id")),
                object_id=academic_degree.uuid,
                attachment_type="copy_of_academic_degree"
            )

        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={"uuid": academic_degree.uuid}
        )

    except Exception as e:
        await db.rollback()
        raise


@router.patch("/public/academic_degrees/{academic_degree_uuid}", response_model=AcademicDegreeResponse)
async def update_academic_degree(
        academic_degree_uuid: str,
        academic_degree: AcademicDegreeUpdate,
        service: ProfileService = Depends(get_academic_degree_service)
):
    return await service.update_item(academic_degree_uuid, academic_degree)


@router.delete("/public/academic_degrees/{academic_degree_uuid}")
async def delete_academic_degree(
        academic_degree_uuid: str,
        service: ProfileService = Depends(get_academic_degree_service)
):
    await service.soft_delete(academic_degree_uuid)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Academic degree deleted successfully"})
