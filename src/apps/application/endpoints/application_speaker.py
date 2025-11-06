from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse

from src.apps.application.models import ApplicationSpeaker
from src.apps.application.schemas.application_speaker import ApplicationSpeakerResponse, ApplicationSpeakerCreate, \
    ApplicationSpeakerUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService
from src.services.pagination import PageSchema, PaginationService

router = APIRouter()


@router.get("/public/application_speakers", tags=["Public ApplicationSpeaker API"],
            response_model=PageSchema[ApplicationSpeakerResponse])
async def list_application_rules(page: int = 1, limit: int = 20, search: str = None,
                                 db: AsyncSession = Depends(get_db)):
    query = await BaseService(db, ApplicationSpeaker).get_all(search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get("/public/application_speaker/{application_speaker_uuid}", tags=["Public ApplicationSpeaker API"],
            response_model=ApplicationSpeakerResponse)
async def get_application_speaker(application_speaker_uuid: str, db: AsyncSession = Depends(get_db)):
    return await BaseService(db, ApplicationSpeaker).get_by_id(ApplicationSpeaker, application_speaker_uuid)


@router.post("/public/application_speaker", tags=["Public ApplicationSpeaker API"],
             response_model=ApplicationSpeakerResponse)
async def create_application_speaker(application_speaker: ApplicationSpeakerCreate, db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationSpeaker).create_item(application_speaker)
    return JSONResponse(status_code=status.HTTP_201_CREATED, content="Application speaker created")


@router.patch("/public/application_speaker/{application_speaker_uuid}", tags=["Public ApplicationSpeaker API"])
async def update_application_speaker(application_speaker_uuid: str, application_speaker: ApplicationSpeakerUpdate,
                                     db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationSpeaker).update_item(application_speaker_uuid, application_speaker)
    return JSONResponse(status_code=status.HTTP_200_OK, content="Application speaker updated")


@router.delete("/public/application_speaker/{application_speaker_uuid}", tags=["Public ApplicationSpeaker API"])
async def delete_application_speaker(application_speaker_uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationSpeaker).soft_delete(application_speaker_uuid)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content="Application speaker deleted")
