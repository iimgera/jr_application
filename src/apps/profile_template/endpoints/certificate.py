from typing import List
from fastapi.responses import JSONResponse
from fastapi import APIRouter, Depends, status, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession

from src.apps.attachment.service import parse_form, FileService
from src.apps.profile_template.models import Certificate
from src.apps.profile_template.schemas.certificate import CertificateResponse, CertificateCreate, CertificateUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService
from src.services.pagination import PageSchema, PaginationService
from src.services.reference import ReferenceService

router = APIRouter(tags=['Profile Certificates API'])


@router.get(
    "/public/certificates",
    response_model=PageSchema[CertificateResponse]
)
async def list_certificates(
        page: int = 1,
        limit: int = 20,
        search: str = None,
        db: AsyncSession = Depends(get_db)
):
    query = await BaseService(db, Certificate).get_all(search, page=page, limit=limit)
    result = await PaginationService(db, query, page, limit).paginate()

    for item in result["results"]:
        if item.get("country_id"):
            item["country"] = await ReferenceService.get_country(item["country_id"])
        if item.get("city_id"):
            item["city"] = await ReferenceService.get_city(item["city_id"])

    return result


@router.get(
    "/public/certificates/{certificate_uuid}",
    response_model=CertificateResponse
)
async def get_certificate(
        certificate_uuid: str,
        db: AsyncSession = Depends(get_db)
):
    certificate = await BaseService(db, Certificate).get_by_id(Certificate, certificate_uuid)
    if not certificate:
        raise HTTPException(status_code=404, detail="Certificate not found")

    country = await ReferenceService.get_country(certificate.country_id)
    city = await ReferenceService.get_city(certificate.city_id)

    response = certificate.__dict__
    response["country"] = country
    response["city"] = city
    return response


@router.post(
    "/public/certificates",
)
async def create_certificate(
        certificate: CertificateCreate = Depends(parse_form(CertificateCreate)),
        files: List[UploadFile] = File(None),
        db: AsyncSession = Depends(get_db)
):
    certificate_obj = await BaseService(db, Certificate).create_item(certificate)

    if files:
        file_service = FileService(db)
        await file_service.save_attachments(
            files=files,
            model_type="certificate",
            object_id=certificate_obj.uuid,
            user_id=certificate.user_id,
            attachment_type_id=1,
        )

    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content={"message": "Certificate created"}
    )


@router.patch(
    "/public/certificates/{certificate_uuid}",
)
async def update_certificate(
        certificate_uuid: str,
        certificate: CertificateUpdate,
        db: AsyncSession = Depends(get_db)
):
    await BaseService(db, Certificate).update_item(certificate_uuid, certificate)
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"message": "Certificate updated"}
    )


@router.delete(
    "/public/certificates/{certificate_uuid}",
)
async def delete_certificate(
        certificate_uuid: str,
        db: AsyncSession = Depends(get_db)
):
    await BaseService(db, Certificate).soft_delete(certificate_uuid)
    return JSONResponse(
        status_code=status.HTTP_204_NO_CONTENT,
        content={"message": "Certificate deleted"})
