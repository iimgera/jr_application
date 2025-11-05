from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse

from src.apps.application.models import ApplicationPaper
from src.apps.application.schemas.application_paper import ApplicationPaperResponse, ApplicationPaperCreate, \
    ApplicationPaperUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService
from src.services.pagination import PageSchema, PaginationService

router = APIRouter()


@router.get("/public/application_papers", tags=["Public ApplicationPaper API"],
            response_model=PageSchema[ApplicationPaperResponse])
async def list_application_rules(page: int = 1, limit: int = 20, search: str = None,
                                 db: AsyncSession = Depends(get_db)):
    query = await BaseService(db, ApplicationPaper).get_all(search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get("/public/application_papers/{application_paper_uuid}", tags=["Public ApplicationPaper API"],
            response_model=ApplicationPaperResponse)
async def get_application_rule(application_paper_uuid: str, db: AsyncSession = Depends(get_db)):
    return await BaseService(db, ApplicationPaper).get_by_id(ApplicationPaper, application_paper_uuid)


@router.post("/public/application_papers", tags=["Public ApplicationPaper API"])
async def create_application_paper(application_paper: ApplicationPaperCreate, db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationPaper).create_item(application_paper)
    return JSONResponse(status_code=status.HTTP_201_CREATED, content={"message": "Application paper created"})


@router.patch("/public/application_papers/{application_paper_uuid}", tags=["Public ApplicationPaper API"])
async def update_application_paper(application_paper_uuid: str, application_paper: ApplicationPaperUpdate,
                                   db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationPaper).update_item(application_paper_uuid, application_paper)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Application paper updated"})


@router.delete("/public/application_papers/{application_paper_uuid}", tags=["Public ApplicationPaper API"])
async def delete_application_paper(application_paper_uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationPaper).soft_delete(application_paper_uuid)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content={"message": "Application paper deleted"})
