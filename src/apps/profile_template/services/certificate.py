from typing import Optional
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status, HTTPException

from src.apps.profile_template.models import Certificate
from src.apps.profile_template.schemas.certificate import CertificateCreate, CertificateResponse, CertificateUpdate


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
            is_active: Optional[bool] = None
    ) -> list[CertificateResponse]:
        """Получение списка сертификатов"""
        query = select(Certificate).order_by(Certificate.start_date.desc().nullslast())
        if is_active is not None:
            query = query.filter(Certificate.is_active == is_active)
        if person_id is not None:
            query = query.where(Certificate.person_id == person_id)
        result = await self.session.execute(query)
        certificates = result.scalars().all()
        return [CertificateResponse.model_validator(certificate) for certificate in certificates]

    async def create_certificate(
            self,
            data: CertificateCreate,
            person_id: int
    ) -> CertificateResponse:
        """Создание сертификата"""
        obj = Certificate(**data.model_dump())
        self.session.add(obj)
        await self.session.commit()
        return CertificateResponse.model_validate(obj)

    async def update_certificate(self, uuid: str, data: CertificateUpdate) -> CertificateResponse:
        """Обновление сертификата"""
        patch = data.model_dump(exclude_unset=True)
        result = await self.session.execute(
            update(Certificate)
            .where(Certificate.uuid == uuid)
            .values(**patch)
            .returning(Certificate)
        )
        obj = result.scalar_one_or_none()
        if not obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Сертификат не найден"
            )
        await self.session.commit()
        return CertificateResponse.model_validate(obj)

    async def delete_certificate(self, uuid: str) -> dict:
        result = await self.session.execute(
            delete(Certificate)
            .where(Certificate.uuid == uuid)
            .returning(Certificate.uuid)
        )
        deleted_uuid = result.scalar_one_or_none()
        if not deleted_uuid:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Сертификат не найден")
        await self.session.commit()
        return {"detail": "Удален", "uuid": deleted_uuid}
