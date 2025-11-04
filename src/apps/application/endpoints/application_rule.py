from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse

from src.apps.application.models import ApplicationRule
from src.apps.application.schemas.application_rule import ApplicationRuleResponse, ApplicationRuleCreate, \
    ApplicationRuleUpdate
from src.dependencies.database import get_db
from src.services.base_service import BaseService
from src.services.pagination import PageSchema, PaginationService

router = APIRouter()


@router.get("/public/application_rules", tags=["Public ApplicationRule API"],
            response_model=PageSchema[ApplicationRuleResponse])
async def list_application_rules(page: int = 1, limit: int = 20, search: str = None,
                                 db: AsyncSession = Depends(get_db)):
    query = await BaseService(db, ApplicationRule).get_all(search, page=page, limit=limit)
    return await PaginationService(db, query, page, limit).paginate()


@router.get("/public/application_rules/{application_rule_uuid}", tags=["Public ApplicationRule API"],
            response_model=ApplicationRuleResponse)
async def get_application_rule(application_rule_uuid: str, db: AsyncSession = Depends(get_db)):
    return await BaseService(db, ApplicationRule).get_by_id(ApplicationRule, application_rule_uuid)


@router.post("/public/application_rules", tags=["Public ApplicationRule API"])
async def create_application_rule(application_rule: ApplicationRuleCreate, db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationRule).create_item(application_rule)
    return JSONResponse(status_code=status.HTTP_201_CREATED, content={"message": "Application rule created"})


@router.patch("/public/application_rules/{application_rule_uuid}", tags=["Public ApplicationRule API"])
async def update_application_rule(application_rule_uuid: str, application_rule: ApplicationRuleUpdate,
                                  db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationRule).update_item(application_rule_uuid, application_rule)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Application rule updated"})


@router.delete("/public/application_rules/{application_rule_uuid}", tags=["Public ApplicationRule API"])
async def delete_application_rule(application_rule_uuid: str, db: AsyncSession = Depends(get_db)):
    await BaseService(db, ApplicationRule).soft_delete(application_rule_uuid)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content={"message": "Application rule deleted"})
