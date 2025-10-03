from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.responses import HTMLResponse

from src.apps.application.change_status_service import ChangeStatusService
from src.apps.application.models import ApplicationStatusEnum, TemplateTypeEnum
from src.apps.application.schemas import ApplicationResponse, ApplicationUpdate
from src.apps.application.schemas import ApplicationCreate
from src.apps.application.application_service import ApplicationService
from src.dependencies.database import get_db
from src.services.pagination import PageSchema
from src.services.rbac import rbac
from src.services.reference import ReferenceService

router = APIRouter()


@router.get("/public/applications", tags=["Public API"], response_model=PageSchema[ApplicationResponse])
async def list_applications(page: int = 1, limit: int = 20, search: str = None, db: AsyncSession = Depends(get_db)):
    service = ApplicationService(db)
    return await service.list_applications(page, limit, search)


@router.post("/public/applications", tags=["Public API"], response_model=ApplicationResponse, status_code=201)
async def create_application(application: ApplicationCreate, db: AsyncSession = Depends(get_db)):
    service = ApplicationService(db)
    return await service.create_application(application)


@router.patch("/public/applications/{application_uuid}", tags=["Public API"], response_model=ApplicationResponse)
async def update_application(application_uuid: str, application: ApplicationUpdate, db: AsyncSession = Depends(get_db)):
    service = ApplicationService(db)
    return await service.update_application(application_uuid, application)


@router.get("/statuses")
async def list_statuses():
    return await ReferenceService.get_status(1)


# change_status public
@router.post("/public/applications/{application_uuid}/{status}", tags=["Public API"])
async def sent_for_review_application(
        application_uuid: str,
        status: ApplicationStatusEnum,
        db: AsyncSession = Depends(get_db)
):
    service = ChangeStatusService(db)
    return await service.change_status(application_uuid, status)


# change_status private
@router.get("/private/applications/{application_uuid}/{status}", tags=["Private API"])
async def get_application(
        application_uuid: str,
        status: ApplicationStatusEnum,
        db: AsyncSession = Depends(get_db),
        user_data: dict = Depends(rbac("reference_view")),
):
    service = ChangeStatusService(db)
    return await service.change_status(application_uuid, status)

@router.get("test", tags=["Private API"])
async def test():
    return HTMLResponse(content="test", status_code=200)
