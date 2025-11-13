from typing import List

from fastapi.responses import JSONResponse
from fastapi import APIRouter, Depends, status, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession

from src.apps.attachment.service import parse_form, FileService
from src.apps.profile_template.models import Reward
from src.apps.profile_template.schemas.reward import RewardResponse, RewardCreate, RewardUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService
from src.services.pagination import PageSchema, PaginationService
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
        db: AsyncSession = Depends(get_db)
):
    query = await BaseService(db, Reward).get_all(search, page=page, limit=limit)
    result = await PaginationService(db, query, page, limit).paginate()

    for item in result["results"]:
        if item.get("country_id"):
            item["country"] = await ReferenceService.get_country(item["country_id"])
        if item.get("city_id"):
            item["city"] = await ReferenceService.get_city(item["city_id"])

    return result


@router.get(
    "/public/rewards/{reward_uuid}",
    response_model=RewardResponse
)
async def get_reward(
        reward_uuid: str,
        db: AsyncSession = Depends(get_db)
):
    reward = await BaseService(db, Reward).get_by_id(reward_uuid)
    if not reward:
        raise HTTPException(status_code=404, detail="Reward not found")

    country = await ReferenceService.get_country(reward.country_id)
    city = await ReferenceService.get_city(reward.city_id)

    response = reward.__dict__
    response["country"] = country
    response["city"] = city
    return response


@router.post(
    "/public/rewards",
)
async def create_reward(
        reward: RewardCreate = Depends(parse_form(RewardCreate)),
        files: List[UploadFile] = File(None),
        db: AsyncSession = Depends(get_db)
):
    reward_obj = await BaseService(db, Reward).create_item(reward)

    if files:
        file_service = FileService(db)
        await file_service.save_attachments(
            files=files,
            model_type="reward",
            object_id=reward_obj.uuid,
            user_id=reward.user_id,
            attachment_type_id=1,
        )
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content={"message": "Reward created"}
    )


@router.patch(
    "/public/rewards/{reward_uuid}",
)
async def update_reward(
        reward_uuid: str,
        reward:RewardUpdate,
        db: AsyncSession = Depends(get_db)
):
    await BaseService(db, Reward).update_item(reward_uuid, reward)
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"message": "Reward updated"}
    )


@router.delete(
    "/public/rewards/{reward_uuid}",
)
async def delete_reward(
        reward_uuid: str,
        db: AsyncSession = Depends(get_db)
):
    await BaseService(db,Reward).soft_delete(reward_uuid)
    return JSONResponse(
        status_code=status.HTTP_204_NO_CONTENT,
        content={"message": "Reward deleted"})
