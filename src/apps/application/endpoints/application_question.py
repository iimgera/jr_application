from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse

from src.apps.application.models import ApplicationQuestion
from src.apps.application.schemas.application_question import ApplicationQuestionResponse, ApplicationQuestionCreate, \
    ApplicationQuestionUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService
from src.services.pagination import PageSchema, PaginationService

router = APIRouter()


@router.get("/public/application_questions", tags=["Public ApplicationQuestion API"],
            response_model=PageSchema[ApplicationQuestionResponse])
async def list_application_questions(page: int = 1, limit: int = 20, search: str = None,
                                     db: AsyncSession = Depends(get_db)):
    query = await BaseService(db, ApplicationQuestion).get_all(search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get("/public/application_questions/{uuid}", tags=["Public ApplicationQuestion API"],
            response_model=ApplicationQuestionResponse)
async def get_application_question(uuid: str, db: AsyncSession = Depends(get_db)):
    return await BaseService(db, ApplicationQuestion).get_by_id(ApplicationQuestion, uuid)


@router.post("/public/application_questions", tags=["Public ApplicationQuestion API"],
             response_model=ApplicationQuestionResponse)
async def create_application_question(application_question: ApplicationQuestionCreate,
                                      db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationQuestion).create_item(application_question)
    return JSONResponse(status_code=status.HTTP_201_CREATED, content="Application question created")


@router.patch("/public/application_questions/{application_question_uuid}", tags=["Public ApplicationQuestion API"])
async def update_application_question(application_question_uuid: str, application_question: ApplicationQuestionUpdate,
                                      db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationQuestion).update_item(application_question_uuid, application_question)
    return JSONResponse(status_code=status.HTTP_200_OK, content="Application question updated")


@router.delete("/public/application_questions/{application_question_uuid}", tags=["Public ApplicationQuestion API"])
async def delete_application_question(application_question_uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationQuestion).soft_delete(application_question_uuid)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content="Application question deleted")
