from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse

from src.apps.application.models import ApplicationAnswer
from src.apps.application.schemas.application_answer import ApplicationAnswerResponse, ApplicationAnswerCreate, \
    ApplicationAnswerUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService
from src.services.pagination import PageSchema, PaginationService

router = APIRouter()


@router.get("/public/application_answers", tags=["Public ApplicationAnswer API"],
            response_model=PageSchema[ApplicationAnswerResponse])
async def list_application_answers(page: int = 1, limit: int = 20, search: str = None,
                                   db: AsyncSession = Depends(get_db)):
    query = await BaseService(db, ApplicationAnswer).get_all(search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get("/public/application_answers/{application_answer_uuid}", tags=["Public ApplicationAnswer API"],
            response_model=ApplicationAnswerResponse)
async def get_application_answer(application_answer_uuid: str, db: AsyncSession = Depends(get_db)):
    return await BaseService(db, ApplicationAnswer).get_by_id(ApplicationAnswer, application_answer_uuid)


@router.post("/public/application_answers", tags=["Public ApplicationAnswer API"],
             response_model=ApplicationAnswerResponse)
async def create_application_answer(application_answer: ApplicationAnswerCreate, db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationAnswer).create_item(application_answer)
    return JSONResponse(status_code=status.HTTP_201_CREATED, content={"message": "Application answer created"})


@router.patch("/public/application_answers/{application_answer_uuid}", tags=["Public ApplicationAnswer API"])
async def update_application_answer(application_answer_uuid: str, application_answer: ApplicationAnswerUpdate,
                                    db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationAnswer).update_item(application_answer_uuid, application_answer)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Application answer updated"})


@router.delete("/public/application_answers/{application_answer_uuid}", tags=["Public ApplicationAnswer API"])
async def delete_application_answer(application_answer_uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationAnswer).soft_delete(application_answer_uuid)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content={"message": "Application answer deleted"})
