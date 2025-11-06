from typing import Optional
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status, HTTPException

from src.apps.profile_template.models import Certificate
from src.apps.profile_template.schemas.certificate import CertificateCreate, CertificateResponse
from src.services.pagination import PaginationService


class CertificateService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_uuid(self, uuid: str) -> Certificate:
        """Получение сертификата по uuid"""
        query = (select(Certificate).where(Certificate.uuid == uuid))
        result = await self.session.execute(query)
        obj = result.scalar_one_or_none()
        if not obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Сертификат uuid={uuid} не найден"
            )
        return obj

    async def list_certificates(
            self,
            *,
            person_id: Optional[int] = None,
            is_active: Optional[bool] = None,
            page: int = 1,
            limit: int = 20,
            offset: int = 0,
            search: Optional[str] = None,
    ) -> list[CertificateResponse]:
        """Получение списка сертификатов"""
        query = select(Certificate).order_by(Certificate.start_date.desc().nullslast())
        if is_active is not None:
            query = query.filter(Certificate.is_active == is_active)
        if person_id is not None:
            query = query.where(Certificate.person_id == person_id)

        pagination = PaginationService(self.session, query, page, limit)
        return await pagination.paginate()


    async def create_certificate(self, data: CertificateCreate) -> CertificateResponse:
        """Создание сертификата"""


    async def update_certificate(self, uuid: str, data: CertificateCreate) -> CertificateResponse:
        """Обновление сертификата"""
