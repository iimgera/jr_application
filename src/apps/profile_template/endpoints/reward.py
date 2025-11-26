import json
from typing import List, Optional
from fastapi.responses import JSONResponse
from fastapi import APIRouter, Depends, status, UploadFile, File, Form, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import ValidationError

from src.apps.attachment.service import FileService
from src.apps.profile_template.models import Reward
from src.apps.profile_template.schemas.reward import RewardResponse, RewardCreate, RewardUpdate
from src.dependencies.database import get_db
from src.services.base_service import ProfileService
from src.services.pagination import PageSchema, PaginationService
from src.services.rbac import candidate_only
from src.services.reference import ReferenceService


router = APIRouter(tags=['Profile Rewards API'])


@router.get(
    "/public/rewards",
    response_model=PageSchema[RewardResponse]
)
async def list_rewards(
        page: int = 1,
        limit: int = 20,
        search: str = None,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=Reward, user=user)
    query = await service.get_all(search=search, page=page, limit=limit)
    paginated = await PaginationService(db, query, page, limit).paginate()

    refs = {
        "country_id": ("countries", "country"),
        "city_id": ("cities", "city"),
    }

    await ReferenceService.enrich_with_references(paginated.get("results", []), refs)

    return paginated


@router.get(
    "/public/rewards/{reward_uuid}",
    response_model=RewardResponse
)
async def get_reward(
        reward_uuid: str,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=Reward, user=user)
    reward = await service.get_by_id(reward_uuid, validate_owner=True)
    result = reward.__dict__

    refs = {
        "country_id": ("countries", "country"),
        "city_id": ("cities", "city"),
    }

    await ReferenceService.enrich_item_with_references(result, refs)

    return result


@router.post("/public/rewards")
async def create_reward(
        data: str = Form(
            ...,
            description='JSON данные для Reward '
                        '{"incentive_type": "text",'
                        '"issued_by": "text",'
                        '"country_id": 1,'
                        '"city_id": 1,'
                        '"date": "2022-01-01",'
                        '"additional_info": "text"}'
        ),
        copy_of_reward: Optional[UploadFile] = File(None),
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db),
):
    if not data:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"message": "Data is required"})

    try:
        parsed_data = json.loads(data)
    except json.JSONDecodeError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid JSON format: {str(e)}"
        )

    try:
        reward_data = RewardCreate(**parsed_data)
    except ValidationError as e:
        errors = []
        for err in e.errors():
            loc = err.get("loc", ())
            field = loc[0] if loc else "unknown"
            errors.append({"field": field, "message": err.get("msg", "")})
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"errors": errors}
        )

    await ReferenceService.validate_reference_ids({
        "countries": reward_data.country_id,
        "cities": reward_data.city_id,
    })

    try:
        service = ProfileService(db, model=Reward, user=user)
        reward = await service.create_item(reward_data)
        file_service = FileService(db, user.get("token"))
        if copy_of_reward:
            await file_service.save_attachment(
                file=copy_of_reward,
                model_type="reward",
                user_id=int(user.get("id")),
                object_id=reward.uuid,
                attachment_type="copy_of_reward"
            )

        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={"uuid": reward.uuid}
        )

    except Exception as e:
        await db.rollback()
        raise


@router.patch("/public/rewards/{reward_uuid}", response_model=RewardResponse)
async def update_reward(
        reward_uuid: str,
        reward: RewardUpdate,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    update_data = reward.model_dump(exclude_unset=True)
    await ReferenceService.validate_reference_ids({
        "countries": update_data.get("country_id"),
        "cities": update_data.get("city_id"),
    })

    service = ProfileService(db, model=Reward, user=user)
    return await service.update_item(reward_uuid, reward)


@router.delete("/public/rewards/{reward_uuid}")
async def delete_reward(
        reward_uuid: str,
        user: dict = Depends(candidate_only),
        db: AsyncSession = Depends(get_db)
):
    service = ProfileService(db, model=Reward, user=user)
    await service.soft_delete(reward_uuid)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Reward deleted successfully"})
