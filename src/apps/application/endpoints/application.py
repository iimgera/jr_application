from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from src.apps.application.change_status_service import ChangeStatusService
from src.apps.application.models import ApplicationStatusEnum
from src.apps.application.schemas.application import ApplicationResponse, ApplicationUpdate
from src.apps.application.schemas.application import ApplicationCreate
from src.apps.application.application_service import ApplicationService
from src.dependencies.database import get_db
from src.dependencies.auth import get_current_user_id, get_current_user_data
from src.services.pagination import PageSchema

router = APIRouter()


@router.get("/public/applications", tags=["Public API"], response_model=PageSchema[ApplicationResponse])
async def list_applications(
        page: int = 1,
        limit: int = 20,
        search: str = None,
        competition_id: int = None,
        db: AsyncSession = Depends(get_db)):
    service = ApplicationService(db)
    return await service.list_applications(page, limit, search, competition_id)


@router.post("/public/applications", tags=["Public API"], response_model=ApplicationResponse, status_code=201)
async def create_application(application: ApplicationCreate, db: AsyncSession = Depends(get_db)):
    service = ApplicationService(db)
    return await service.create_application(application)


@router.patch("/public/applications/{application_uuid}", tags=["Public API"], response_model=ApplicationResponse)
async def update_application(application_uuid: str, application: ApplicationUpdate, db: AsyncSession = Depends(get_db)):
    service = ApplicationService(db)
    return await service.update_application(application_uuid, application)


@router.delete("/public/applications/{application_uuid}", tags=["Public API"])
async def delete_application(application_uuid: str, db: AsyncSession = Depends(get_db)):
    service = ApplicationService(db)
    application = await service.get_application_by_uuid(application_uuid)
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    if application.status.value != ApplicationStatusEnum.created.value:
        raise HTTPException(status_code=400, detail="Application cannot be deleted")
    return await service.delete_application(application_uuid)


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
