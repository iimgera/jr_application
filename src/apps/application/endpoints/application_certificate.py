import json
from typing import Optional
from fastapi import APIRouter, Depends, Form, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse, Response

from src.apps.application.models import ApplicationCertificate
from src.apps.application.schemas.application_certificate import ApplicationCertificateResponse, \
    ApplicationCertificateCreate, \
    ApplicationCertificateUpdate
from src.apps.attachment.service import FileService
from src.dependencies.database import get_db
from src.services.base_service import ApplicationChildService
from src.services.pagination import PageSchema, PaginationService
from src.services.rbac import candidate_only
from src.services.reference import ReferenceService

router = APIRouter()


@router.get(
    "/public/application_certificates", tags=["Public ApplicationCertificate API"],
    response_model=PageSchema[ApplicationCertificateResponse]
)
async def list_application_certificates(
        application_uuid: str,
        page: int = 1,
        limit: int = 20,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ApplicationChildService(db=db, model=ApplicationCertificate, user=user)
    query = await service.get_all_by_application(
        application_uuid=application_uuid,
        validate_owner=True
    )
    paginated = await PaginationService(db, query, page, limit).paginate()

    refs = {
        "country_id": ("countries", "country"),
        "city_id": ("cities", "city"),
    }

    await ReferenceService.enrich_with_references(paginated.get("results", []), refs)

    return paginated


@router.get(
    "/public/application_certificates/{application_certificate_uuid}",
    tags=["Public ApplicationCertificate API"],
    response_model=ApplicationCertificateResponse
)
async def get_application_certificate(
        application_certificate_uuid: str,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ApplicationChildService(db=db, model=ApplicationCertificate, user=user)
    application_certificate = await service.get_by_id(application_certificate_uuid, validate_owner=True)
    result = application_certificate.__dict__

    refs = {
        "country_id": ("countries", "country"),
        "city_id": ("cities", "city"),
    }

    await ReferenceService.enrich_item_with_references(result, refs)

    return result


@router.post(
    "/public/application_certificates/{application_uuid}",
    tags=["Public ApplicationCertificate API"],
    status_code=status.HTTP_201_CREATED
)
async def create_application_certificate(
        application_uuid: str,
        data: str = Form(
            ...,
            description='JSON данные для ApplicationCertificate '
                        '{"topic": "text",'
                        '"issued_by": "text",'
                        '"country_id": 1,'
                        '"city_id": 1,'
                        '"start_date": "2022-01-01",'
                        '"end_date": "2022-12-31",'
                        '"additional_info": "text"}'
        ),
        certificate_copy: Optional[UploadFile] = File(None),
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db),
):
    if not data:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"message": "Data is required"})

    try:
        service = ApplicationChildService(db=db, model=ApplicationCertificate, user=user)
        certificate_data = ApplicationCertificateCreate(**json.loads(data))

        await ReferenceService.validate_reference_ids({
            "countries": certificate_data.country_id,
            "cities": certificate_data.city_id,
        })

        certificate = await service.create_item(certificate_data, application_uuid=application_uuid)

        file_service = FileService(db, user.get("token"))
        if certificate_copy:
            await file_service.save_attachment(
                file=certificate_copy,
                model_type="application_certificate",
                user_id=int(user.get("id")),
                object_id=certificate.uuid,
                attachment_type="certificate_copy"
            )

        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={"uuid": certificate.uuid}
        )

    except Exception as e:
        await db.rollback()
        raise


@router.patch("/public/application_certificates/{application_certificate_uuid}", tags=["Public ApplicationCertificate API"])
async def update_application_certificate(
        application_certificate_uuid: str,
        application_certificate: ApplicationCertificateUpdate,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ApplicationChildService(db, model=ApplicationCertificate, user=user)

    update_data = application_certificate.model_dump(exclude_unset=True)
    await ReferenceService.validate_reference_ids({
        "countries": update_data.get("country_id"),
        "cities": update_data.get("city_id"),
    })

    await service.update_item(application_certificate_uuid, application_certificate)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "ok"})


@router.delete("/public/application_certificates/{application_certificate_uuid}", tags=["Public ApplicationCertificate API"])
async def delete_application_certificate(
        application_certificate_uuid: str,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ApplicationChildService(db, model=ApplicationCertificate, user=user)
    await service.soft_delete(application_certificate_uuid)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
