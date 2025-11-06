from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse

from src.apps.application.models import ApplicationAttachment
from src.apps.application.schemas.application_attachment import ApplicationAttachmentResponse, \
    ApplicationAttachmentCreate, \
    ApplicationAttachmentUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService
from src.services.pagination import PageSchema, PaginationService

router = APIRouter()


@router.get("/public/application_attachments", tags=["Public ApplicationAttachment API"],
            response_model=PageSchema[ApplicationAttachmentResponse])
async def list_application_attachments(page: int = 1, limit: int = 20, search: str = None,
                                       db: AsyncSession = Depends(get_db)):
    query = await BaseService(db, ApplicationAttachment).get_all(search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get("/public/application_attachment/{application_attachment_uuid}", tags=["Public ApplicationAttachment API"],
            response_model=ApplicationAttachmentResponse)
async def get_application_attachment(application_attachment_uuid: str, db: AsyncSession = Depends(get_db)):
    return await BaseService(db, ApplicationAttachment).get_by_id(ApplicationAttachment, application_attachment_uuid)


@router.post("/public/application_attachment", tags=["Public ApplicationAttachment API"],
             response_model=ApplicationAttachmentResponse)
async def create_application_attachment(application_attachment: ApplicationAttachmentCreate,
                                        db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationAttachment).create_item(application_attachment)
    return JSONResponse(status_code=status.HTTP_201_CREATED, content={"message": "Application attachment created"})


@router.patch("/public/application_attachments/{application_attachment_uuid}",
              tags=["Public ApplicationAttachment API"])
async def update_application_attachment(application_attachment_uuid: str,
                                        application_attachment: ApplicationAttachmentUpdate,
                                        db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationAttachment).update_item(application_attachment_uuid, application_attachment)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Application attachment updated"})


@router.delete("/public/application_attachments/{application_attachment_uuid}",
               tags=["Public ApplicationAttachment API"])
async def delete_application_attachment(application_attachment_uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationAttachment).soft_delete(application_attachment_uuid)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content={"message": "Application attachment deleted"})
