import json
from typing import List, Optional
from fastapi.responses import JSONResponse
from fastapi import APIRouter, Depends, status, UploadFile, File, Form, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import ValidationError

from src.apps.attachment.service import FileService
from src.apps.profile_template.models import Certificate
from src.apps.profile_template.schemas.certificate import CertificateResponse, CertificateCreate, CertificateUpdate
from src.dependencies.database import get_db
from src.services.base_service import ProfileService
from src.services.pagination import PageSchema, PaginationService
from src.services.rbac import candidate_only


router = APIRouter(tags=['Profile Certificates API'])


def get_certificate_service(
        db: AsyncSession = Depends(get_db),
        user: dict = Depends(candidate_only)
) -> ProfileService:
    return ProfileService(
        db=db,
        model=Certificate,
        user_id=int(user.get("user_id"))
    )


@router.get(
    "/public/certificates",
    response_model=PageSchema[CertificateResponse]
)
async def list_certificates(
        page: int = 1,
        limit: int = 20,
        search: str = None,
        service: ProfileService = Depends(get_certificate_service),
        db: AsyncSession = Depends(get_db)
):
    query = await service.get_all(search=search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get(
    "/public/certificates/{certificate_uuid}",
    response_model=CertificateResponse
)
async def get_certificate(
        certificate_uuid: str,
        service: ProfileService = Depends(get_certificate_service)
):
    return await service.get_by_id(certificate_uuid, validate_owner=True)


@router.post("/public/certificates")
async def create_certificate(
        data: str = Form(
            ...,
            description='JSON данные для Certificate '
                        '{"topic": "text",'
                        '"issued_by": "text",'
                        '"country_id": 1,'
                        '"city_id": 1,'
                        '"start_date": "2022-01-01",'
                        '"end_date": "2022-12-31",'
                        '"additional_info": "text"}'
        ),
        files: Optional[List[UploadFile]] = File(None),
        service: ProfileService = Depends(get_certificate_service),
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
        certificate_data = CertificateCreate(**parsed_data)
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
        certificate = await service.create_item(certificate_data)

        if files:
            file_service = FileService(db, user.get("token"))
            await file_service.save_attachments(
                files=files,
                model_type="certificate",
                user_id=int(user.get("user_id")),
                object_id=certificate.uuid,
                attachment_type_id=1,
            )

        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={"uuid": certificate.uuid}
        )

    except Exception as e:
        await db.rollback()
        raise


@router.patch("/public/certificates/{certificate_uuid}", response_model=CertificateResponse)
async def update_certificate(
        certificate_uuid: str,
        certificate: CertificateUpdate,
        service: ProfileService = Depends(get_certificate_service)
):
    return await service.update_item(certificate_uuid, certificate)


@router.delete("/public/certificates/{certificate_uuid}")
async def delete_certificate(
        certificate_uuid: str,
        service: ProfileService = Depends(get_certificate_service)
):
    await service.soft_delete(certificate_uuid)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Certificate deleted successfully"})
