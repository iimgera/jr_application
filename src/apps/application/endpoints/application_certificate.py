from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse

from src.apps.application.models import ApplicationCertificate
from src.apps.application.schemas.application_certificate import ApplicationCertificateResponse, \
    ApplicationCertificateCreate, \
    ApplicationCertificateUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService
from src.services.pagination import PageSchema, PaginationService

router = APIRouter()


@router.get("/public/application_certificates", tags=["Public ApplicationCertificate API"],
            response_model=PageSchema[ApplicationCertificateResponse])
async def list_application_certificates(page: int = 1, limit: int = 20, search: str = None,
                                        db: AsyncSession = Depends(get_db)):
    query = await BaseService(db, ApplicationCertificate).get_all(search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get("/public/application_certificates/{application_certificate_uuid}", tags=["Public ApplicationCertificate API"],
            response_model=ApplicationCertificateResponse)
async def get_application_certificate(uuid: str, db: AsyncSession = Depends(get_db)):
    return await BaseService(db, ApplicationCertificate).get_by_id(ApplicationCertificate, uuid)


@router.post("/public/application_certificates", tags=["Public ApplicationCertificate API"])
async def create_application_certificate(application_certificate: ApplicationCertificateCreate,
                                         db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationCertificate).create_item(application_certificate)
    return JSONResponse(status_code=status.HTTP_201_CREATED, content={"message": "Application certificate created"})


@router.patch("/public/application_certificates/{application_certificate_uuid}",
              tags=["Public ApplicationCertificate API"])
async def update_application_certificate(application_certificate_uuid: str,
                                         application_certificate: ApplicationCertificateUpdate,
                                         db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationCertificate).update_item(application_certificate_uuid, application_certificate)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Application certificate updated"})


@router.delete("/public/application_certificates/{application_certificate_uuid}",
               tags=["Public ApplicationCertificate API"])
async def delete_application_certificate(application_certificate_uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationCertificate).soft_delete(application_certificate_uuid)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content={"message": "Application certificate deleted"})
