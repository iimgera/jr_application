from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse

from src.apps.application.models import ApplicationReward
from src.apps.application.schemas.application_reward import ApplicationRewardResponse, \
    ApplicationRewardCreate, \
    ApplicationRewardUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService
from src.services.pagination import PageSchema, PaginationService

router = APIRouter()


@router.get("/public/application_rewards", tags=["Public ApplicationReward API"],
            response_model=PageSchema[ApplicationRewardResponse])
async def list_application_rewards(page: int = 1, limit: int = 20, search: str = None,
                                   db: AsyncSession = Depends(get_db)):
    query = await BaseService(db, ApplicationReward).get_all(search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get("/public/application_reward/{application_reward_uuid}", tags=["Public ApplicationReward API"],
            response_model=ApplicationRewardResponse)
async def get_application_reward(application_reward_uuid: str, db: AsyncSession = Depends(get_db)):
    return await BaseService(db, ApplicationReward).get_by_id(ApplicationReward, application_reward_uuid)


@router.post("/public/application_rewards", tags=["Public ApplicationReward API"])
async def create_application_reward(application_reward: ApplicationRewardCreate, db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationReward).create_item(application_reward)
    return JSONResponse(status_code=status.HTTP_201_CREATED, content={"message": "Application reward created"})


@router.patch("/public/application_rewards/{application_reward_uuid}", tags=["Public ApplicationReward API"])
async def update_application_reward(application_reward_uuid: str, application_reward: ApplicationRewardUpdate,
                                    db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationReward).update_item(application_reward_uuid, application_reward)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Application reward updated"})


@router.delete("/public/application_rewards/{application_reward_uuid}", tags=["Public ApplicationReward API"])
async def delete_application_reward(application_reward_uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationReward).soft_delete(application_reward_uuid)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content={"message": "Application reward deleted"})
