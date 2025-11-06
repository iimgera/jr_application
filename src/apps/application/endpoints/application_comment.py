from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse

from src.apps.application.models import ApplicationComment
from src.apps.application.schemas.application_comment import ApplicationCommentResponse, ApplicationCommentCreate, \
    ApplicationCommentUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService
from src.services.pagination import PageSchema, PaginationService

router = APIRouter()


@router.get("/public/application_comments", tags=["Public ApplicationComment API"],
            response_model=PageSchema[ApplicationCommentResponse])
async def list_application_comments(page: int = 1, limit: int = 20, search: str = None,
                                    db: AsyncSession = Depends(get_db)):
    query = await BaseService(db, ApplicationComment).get_all(search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get("/public/application_comment/{application_comment_uuid}", tags=["Public ApplicationComment API"],
            response_model=ApplicationCommentResponse)
async def get_application_comment(application_comment_uuid: str, db: AsyncSession = Depends(get_db)):
    return await BaseService(db, ApplicationComment).get_by_id(ApplicationComment, application_comment_uuid)


@router.post("/public/application_comment", tags=["Public ApplicationComment API"],
             response_model=ApplicationCommentResponse)
async def create_application_comment(application_comment: ApplicationCommentCreate, db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationComment).create_item(application_comment)
    return JSONResponse(status_code=status.HTTP_201_CREATED, content={"message": "Application comment created"})


@router.patch("/public/application_comments/{application_comment_uuid}", tags=["Public ApplicationComment API"])
async def update_application_comment(application_comment_uuid: str, application_comment: ApplicationCommentUpdate,
                                     db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationComment).update_item(application_comment_uuid, application_comment)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Application comment updated"})


@router.delete("/public/application_comments/{application_comment_uuid}", tags=["Public ApplicationComment API"])
async def delete_application_comment(application_comment_uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationComment).soft_delete(application_comment_uuid)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content={"message": "Application comment deleted"})
