from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from src.apps.profile_template.schemas.certificate import CertificateResponse
from src.apps.profile_template.services.certificate import CertificateService
from src.dependencies.database import get_db


router = APIRouter(prefix='/api/v1', tags=['Сертификаты'])


@router.get(
    '/certificates',
    summary='Получение списка сертификатов',
    response_model=List[CertificateResponse]
)
async def list_certificates(
        db: AsyncSession = Depends(get_db),
):
    try:
        service = CertificateService(db)
        return await service.list_certificates()
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
