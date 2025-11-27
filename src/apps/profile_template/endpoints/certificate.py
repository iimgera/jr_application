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
from src.services.reference import ReferenceService
from src.services.pagination import PageSchema, PaginationService
from src.services.rbac import candidate_only


router = APIRouter(tags=['Profile Certificates API'])


@router.get(
    "/public/certificates",
    response_model=PageSchema[CertificateResponse]
)
async def list_certificates(
        page: int = 1,
        limit: int = 20,
        search: str = None,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=Certificate, user=user)
    query = await service.get_all(search=search, page=page, limit=limit)
    paginated = await PaginationService(db, query, page, limit).paginate()

    refs = {
        "country_id": ("countries", "country"),
        "city_id": ("cities", "city"),
    }

    await ReferenceService.enrich_with_references(paginated.get("results", []), refs)

    return paginated


@router.get(
    "/public/certificates/{certificate_uuid}",
    response_model=CertificateResponse
)
async def get_certificate(
        certificate_uuid: str,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=Certificate, user=user)
    certificate = await service.get_by_id(certificate_uuid, validate_owner=True)
    result = certificate.__dict__

    refs = {
        "country_id": ("countries", "country"),
        "city_id": ("cities", "city"),
    }

    await ReferenceService.enrich_item_with_references(result, refs)

    return result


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
        copy_of_certificate: Optional[UploadFile] = File(None),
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

    await ReferenceService.validate_reference_ids({
        "countries": certificate_data.country_id,
        "cities": certificate_data.city_id,
    })

    try:
        service = ProfileService(db, model=Certificate, user=user)
        certificate = await service.create_item(certificate_data)

        file_service = FileService(db, user.get("token"))
        if copy_of_certificate:
            await file_service.save_attachment(
                file=copy_of_certificate,
                model_type="certificate",
                user_id=int(user.get("id")),
                object_id=certificate.uuid,
                attachment_type="copy_of_certificate"
            )

        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={"uuid": certificate.uuid}
        )

    except Exception as e:
        await db.rollback()
        raise


@router.patch("/public/certificates/{certificate_uuid}")
async def update_certificate(
        certificate_uuid: str,
        certificate: CertificateUpdate,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    update_data = certificate.model_dump(exclude_unset=True)
    await ReferenceService.validate_reference_ids({
        "countries": update_data.get("country_id"),
        "cities": update_data.get("city_id"),
    })
    service = ProfileService(db, model=Certificate, user=user)
    await service.update_item(certificate_uuid, certificate)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "ok"})


@router.delete("/public/certificates/{certificate_uuid}")
async def delete_certificate(
        certificate_uuid: str,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=Certificate, user=user)
    await service.soft_delete(certificate_uuid)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Certificate deleted successfully"})
