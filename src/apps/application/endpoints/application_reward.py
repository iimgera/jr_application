import json
from typing import Optional
from fastapi import APIRouter, Depends, Form, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse, Response

from src.apps.application.models import ApplicationReward
from src.apps.application.schemas.application_reward import ApplicationRewardResponse, \
    ApplicationRewardCreate, \
    ApplicationRewardUpdate
from src.apps.attachment.service import FileService
from src.dependencies.database import get_db
from src.services.base_service import ApplicationChildService
from src.services.pagination import PageSchema, PaginationService
from src.services.rbac import candidate_only
from src.services.reference import ReferenceService

router = APIRouter()


@router.get(
    "/public/application_rewards", tags=["Public ApplicationReward API"],
    response_model=PageSchema[ApplicationRewardResponse]
)
async def list_application_rewards(
        application_uuid: str,
        page: int = 1,
        limit: int = 20,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ApplicationChildService(db=db, model=ApplicationReward, user=user)
    query = await service.get_all_by_application(
        application_uuid=application_uuid,
        validate_owner=True
    )
    paginated = await PaginationService(db, query, page, limit).paginate()

    refs = {
        "country_id": ("countries", "country")
    }

    await ReferenceService.enrich_with_references(paginated.get("results", []), refs)

    return paginated


@router.get(
    "/public/application_rewards/{application_reward_uuid}",
    tags=["Public ApplicationReward API"],
    response_model=ApplicationRewardResponse
)
async def get_application_reward(
        application_reward_uuid: str,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ApplicationChildService(db=db, model=ApplicationReward, user=user)
    application_reward = await service.get_by_id(application_reward_uuid, validate_owner=True)
    result = application_reward.__dict__

    refs = {
        "country_id": ("countries", "country")
    }

    await ReferenceService.enrich_item_with_references(result, refs)

    return result


@router.post(
    "/public/application_rewards/{application_uuid}",
    tags=["Public ApplicationReward API"],
    status_code=status.HTTP_201_CREATED
)
async def create_application_reward(
        application_uuid: str,
        data: str = Form(
            ...,
            description='JSON данные для ApplicationReward '
                        '{"incentive_type": 1,'
                        '"issued_by": "text",'
                        '"date": "2022-01-01T12:00:00",'
                        '"country_id": 1,'
                        '"city_id": 1,'
                        '"additional_info": "text"}'
        ),
        reward_document: Optional[UploadFile] = File(None),
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db),
):
    if not data:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"message": "Data is required"})

    try:
        service = ApplicationChildService(db=db, model=ApplicationReward, user=user)
        reward_data = ApplicationRewardCreate(**json.loads(data))

        await ReferenceService.validate_reference_ids({
            "countries": reward_data.country_id
        })

        reward = await service.create_item(reward_data, application_uuid=application_uuid)

        file_service = FileService(db, user.get("token"))
        if reward_document:
            await file_service.save_attachment(
                file=reward_document,
                model_type="application_reward",
                user_id=int(user.get("id")),
                object_id=reward.uuid,
                attachment_type="reward_document"
            )

        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={"uuid": reward.uuid}
        )

    except Exception as e:
        await db.rollback()
        raise


@router.patch("/public/application_rewards/{application_reward_uuid}", tags=["Public ApplicationReward API"])
async def update_application_reward(
        application_reward_uuid: str,
        application_reward: ApplicationRewardUpdate,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ApplicationChildService(db, model=ApplicationReward, user=user)

    update_data = application_reward.model_dump(exclude_unset=True)
    await ReferenceService.validate_reference_ids({
        "countries": update_data.get("country_id")
    })

    await service.update_item(application_reward_uuid, application_reward)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "ok"})


@router.delete("/public/application_rewards/{application_reward_uuid}", tags=["Public ApplicationReward API"])
async def delete_application_reward(
        application_reward_uuid: str,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ApplicationChildService(db, model=ApplicationReward, user=user)
    await service.soft_delete(application_reward_uuid)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
