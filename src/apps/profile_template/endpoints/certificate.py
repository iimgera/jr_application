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
from src.services.reference import ReferenceService, _reference_dict_to_map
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
        user=user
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
    paginated = await PaginationService(db, query, page, limit).paginate()
    refs = {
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
    maps = {field: _reference_dict_to_map(task.result()) if task.result() else {}
            for field, task in tasks.items()}

    for item in paginated.get("results", []):
        for field, (_, out_key) in refs.items():
            ref_id = item.get(field)
            ref_map = maps.get(field, {})
            item[out_key] = ref_map.get(ref_id) or ref_map.get(str(ref_id)) if ref_id else None
    return paginated


@router.get(
    "/public/certificates/{certificate_uuid}",
    response_model=CertificateResponse
)
async def get_certificate(
        certificate_uuid: str,
        service: ProfileService = Depends(get_certificate_service)
):
    certificate = await service.get_by_id(certificate_uuid, validate_owner=True)
    result = certificate.__dict__

    if certificate.country_id:
        try:
            result["country"] = await ReferenceService.get_reference_item("countries", certificate.country_id)
        except Exception:
            result["country"] = None
    if certificate.city_id:
        try:
            result["city"] = await ReferenceService.get_reference_item("cities", certificate.city_id)
        except Exception:
            result["city"] = None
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

    if certificate_data.country_id:
        await ReferenceService.get_reference_item("countries", certificate_data.country_id)
    if certificate_data.city_id:
        await ReferenceService.get_reference_item("cities", certificate_data.city_id)

    try:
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


@router.patch("/public/certificates/{certificate_uuid}", response_model=CertificateResponse)
async def update_certificate(
        certificate_uuid: str,
        certificate: CertificateUpdate,
        service: ProfileService = Depends(get_certificate_service)
):
    update_data = certificate.model_dump(exclude_unset=True)
    if update_data.get("country_id"):
        await ReferenceService.get_reference_item("countries", update_data.get("country_id"))
    if update_data.get("city_id"):
        await ReferenceService.get_reference_item("cities", update_data.get("city_id"))
    return await service.update_item(certificate_uuid, certificate)


@router.delete("/public/certificates/{certificate_uuid}")
async def delete_certificate(
        certificate_uuid: str,
        service: ProfileService = Depends(get_certificate_service)
):
    await service.soft_delete(certificate_uuid)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Certificate deleted successfully"})
