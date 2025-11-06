from fastapi.responses import JSONResponse
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.apps.profile_template.models import Certificate
from src.apps.profile_template.schemas.certificate import CertificateResponse, CertificateCreate, CertificateUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService
from src.services.pagination import PageSchema, PaginationService


router = APIRouter(tags=['Сертификаты'])



@router.get(
    "/public/certificates",
    summary='Получение списка сертификатов',
    response_model=PageSchema[CertificateResponse]
)
async def list_certificates(
        page: int = 1,
        limit: int = 20,
        search: str = None,
        db: AsyncSession = Depends(get_db)
):
    query = await BaseService(db, Certificate).get_all(search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get(
    "/public/certificates/{certificate_uuid}",
    summary='Получение сертификата по id',
     response_model=CertificateResponse
)
async def get_certificates(
        certificate_uuid: str,
        db: AsyncSession = Depends(get_db)
):
    return await BaseService(db, Certificate).get_by_id(Certificate, certificate_uuid)


@router.post(
    "/public/certificates",
    summary='Создание сертификата'
)
async def create_certificate(
        certificate: CertificateCreate,
        db: AsyncSession = Depends(get_db)
):
    await BaseService(db, Certificate).create_item(certificate)
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content={"message": "Сертификат создан"}
    )


@router.patch(
    "/public/certificates/{certificate_uuid}",
    summary='Обновление сертификата'
)
async def update_certificate(
        certificate_uuid: str,
        certificate: CertificateUpdate,
        db: AsyncSession = Depends(get_db)
):
    await BaseService(db, Certificate).update_item(certificate_uuid, certificate)
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"message": "Сертификат обновлен"}
    )


@router.delete(
    "/public/certificates/{certificate_uuid}",
    summary='Удаление сертификата'
)
async def delete_certificate(
        certificate_uuid: str,
        db: AsyncSession = Depends(get_db)
):
    await BaseService(db, Certificate).soft_delete(certificate_uuid)
    return JSONResponse(
        status_code=status.HTTP_204_NO_CONTENT,
        content={"message": "Сертификат удален"})
