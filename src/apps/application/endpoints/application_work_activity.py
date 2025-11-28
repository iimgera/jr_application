import json
from typing import Optional
from fastapi import APIRouter, Depends, Form, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse, Response

from src.apps.application.models import ApplicationWorkActivity
from src.apps.application.schemas.application_work_activity import ApplicationWorkActivityResponse, \
    ApplicationWorkActivityCreate, \
    ApplicationWorkActivityUpdate
from src.apps.attachment.service import FileService
from src.dependencies.database import get_db
from src.services.base_service import ApplicationChildService
from src.services.pagination import PageSchema, PaginationService
from src.services.rbac import candidate_only
from src.services.reference import ReferenceService

router = APIRouter()


@router.get(
    "/public/application_work_activities", tags=["Public ApplicationWorkActivity API"],
    response_model=PageSchema[ApplicationWorkActivityResponse]
)
async def list_application_work_activities(
        application_uuid: str,
        page: int = 1,
        limit: int = 20,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ApplicationChildService(db=db, model=ApplicationWorkActivity, user=user)
    query = await service.get_all_by_application(
        application_uuid=application_uuid,
        validate_owner=True
    )
    paginated = await PaginationService(db, query, page, limit).paginate()

    refs = {
        "position_id": ("positions", "position"),
    }

    await ReferenceService.enrich_with_references(paginated.get("results", []), refs)

    return paginated


@router.get(
    "/public/application_work_activities/{application_work_activity_uuid}",
    tags=["Public ApplicationWorkActivity API"],
    response_model=ApplicationWorkActivityResponse
)
async def get_application_work_activity(
        application_work_activity_uuid: str,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ApplicationChildService(db=db, model=ApplicationWorkActivity, user=user)
    application_work_activity = await service.get_by_id(application_work_activity_uuid, validate_owner=True)
    result = application_work_activity.__dict__

    refs = {
        "position_id": ("positions", "position"),
    }

    await ReferenceService.enrich_item_with_references(result, refs)

    return result


@router.post(
    "/public/application_work_activities/{application_uuid}",
    tags=["Public ApplicationWorkActivity API"],
    status_code=status.HTTP_201_CREATED
)
async def create_application_work_activity(
        application_uuid: str,
        data: str = Form(
            ...,
            description='JSON данные для ApplicationWorkActivity '
                        '{"organization_name": "text",'
                        '"position_id": 1,'
                        '"start_date": "2022-01-01",'
                        '"end_date": "2022-12-31",'
                        '"actual_work": false}'
        ),
        work_record: Optional[UploadFile] = File(None),
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db),
):
    if not data:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"message": "Data is required"})

    try:
        service = ApplicationChildService(db=db, model=ApplicationWorkActivity, user=user)
        work_activity_data = ApplicationWorkActivityCreate(**json.loads(data))

        await ReferenceService.validate_reference_ids({
            "positions": work_activity_data.position_id,
        })

        work_activity = await service.create_item(work_activity_data, application_uuid=application_uuid)

        file_service = FileService(db, user.get("token"))
        if work_record:
            await file_service.save_attachment(
                file=work_record,
                model_type="application_work_activity",
                user_id=int(user.get("id")),
                object_id=work_activity.uuid,
                attachment_type="work_record"
            )

        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={"uuid": work_activity.uuid}
        )

    except Exception as e:
        await db.rollback()
        raise


@router.patch("/public/application_work_activities/{application_work_activity_uuid}", tags=["Public ApplicationWorkActivity API"])
async def update_application_work_activity(
        application_work_activity_uuid: str,
        application_work_activity: ApplicationWorkActivityUpdate,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ApplicationChildService(db, model=ApplicationWorkActivity, user=user)

    update_data = application_work_activity.model_dump(exclude_unset=True)
    await ReferenceService.validate_reference_ids({
        "positions": update_data.get("position_id"),
    })

    await service.update_item(application_work_activity_uuid, application_work_activity)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "ok"})


@router.delete("/public/application_work_activities/{application_work_activity_uuid}", tags=["Public ApplicationWorkActivity API"])
async def delete_application_work_activity(
        application_work_activity_uuid: str,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ApplicationChildService(db, model=ApplicationWorkActivity, user=user)
    await service.soft_delete(application_work_activity_uuid)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
