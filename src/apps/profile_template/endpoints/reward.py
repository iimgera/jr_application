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


router = APIRouter(tags=['Profile Rewards API'])


def get_reward_service(
        db: AsyncSession = Depends(get_db),
        user: dict = Depends(candidate_only)
) -> ProfileService:
    return ProfileService(
        db=db,
        model=Reward,
        user_id=int(user.get("user_id"))
    )


@router.get(
    "/public/rewards",
    response_model=PageSchema[RewardResponse]
)
async def list_rewards(
        page: int = 1,
        limit: int = 20,
        search: str = None,
        service: ProfileService = Depends(get_reward_service),
        db: AsyncSession = Depends(get_db)
):
    query = await service.get_all(search=search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get(
    "/public/rewards/{reward_uuid}",
    response_model=RewardResponse
)
async def get_reward(
        reward_uuid: str,
        service: ProfileService = Depends(get_reward_service)
):
    return await service.get_by_id(reward_uuid, validate_owner=True)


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
        files: Optional[List[UploadFile]] = File(None),
        service: ProfileService = Depends(get_reward_service),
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

    try:
        reward = await service.create_item(reward_data)

        if files:
            file_service = FileService(db, user.get("token"))
            await file_service.save_attachments(
                files=files,
                model_type="reward",
                user_id=int(user.get("user_id")),
                object_id=reward.uuid,
                attachment_type_id=1,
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
        service: ProfileService = Depends(get_reward_service)
):
    return await service.update_item(reward_uuid, reward)


@router.delete("/public/rewards/{reward_uuid}")
async def delete_reward(
        reward_uuid: str,
        service: ProfileService = Depends(get_reward_service)
):
    await service.soft_delete(reward_uuid)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Reward deleted successfully"})
