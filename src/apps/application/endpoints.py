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


# Change status application Public API
@router.post("/public/applications/{application_uuid}/sent_for_review", tags=["Public API"])
async def sent_for_review_application(
        application_uuid: str,
        db: AsyncSession = Depends(get_db),
        # user_data: dict = Depends(rbac("reference_view")),
):
    service = ChangeStatusService(db)
    return await service.change_status(application_uuid, ApplicationStatusEnum.sent_for_review)


# Change status application Private API
@router.post("/private/applications/{application_uuid}/accepted_for_consideration", tags=["Private API"])
async def accepted_for_consideration_application(
        application_uuid: str,
        db: AsyncSession = Depends(get_db),
        # user_data: dict = Depends(rbac("reference_view")),
):
    service = ChangeStatusService(db)
    return await service.change_status(application_uuid, ApplicationStatusEnum.accepted_for_consideration)


# Change status application Private API
@router.post("/private/applications/{application_uuid}/rework_required", tags=["Private API"])
async def rework_required_application(
        application_uuid: str,
        db: AsyncSession = Depends(get_db),
        # user_data: dict = Depends(rbac("reference_view")),
):
    service = ChangeStatusService(db)
    return await service.change_status(application_uuid, ApplicationStatusEnum.rework_required)


# Change status application Private API
@router.post("/private/applications/{application_uuid}/rejected", tags=["Private API"])
async def rejected_application(
        application_uuid: str,
        db: AsyncSession = Depends(get_db),
        # user_data: dict = Depends(rbac("reference_view")),
):
    service = ChangeStatusService(db)
    return await service.change_status(application_uuid, ApplicationStatusEnum.rejected)


# Change status application Private API
@router.post("/private/applications/{application_uuid}/admitted_to_test", tags=["Private API"])
async def admitted_to_test_application(
        application_uuid: str,
        db: AsyncSession = Depends(get_db),
        # user_data: dict = Depends(rbac("reference_view")),
):
    service = ChangeStatusService(db)
    return await service.change_status(application_uuid, ApplicationStatusEnum.admitted_to_test)
