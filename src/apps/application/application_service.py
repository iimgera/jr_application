from typing import Optional
import requests
from fastapi import HTTPException
from sqlalchemy import extract
from sqlalchemy import or_, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from datetime import datetime
from src.apps.application.models import Application, ApplicationStatusEnum, ApplicationHistory, ApplicationRule
from src.apps.application.schemas.application import ApplicationCreate, ApplicationUpdate
from src.services.pagination import PaginationService


class ApplicationService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_competition_by_id(self, competition_id: int) -> dict:
        response = requests.get(f"http://10.2.244.100:8003/api/v1/public/competitions/{competition_id}")
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=404, detail="Competition not found")

    async def generate_number(self, competition_id: int) -> str:
        current_year = datetime.utcnow().year
        result = await self.db.execute(
            select(func.count())
            .select_from(Application)
            .where(extract('year', Application.created_at) == current_year)
        )
        current_count = result.scalar() or 0
        seq = current_count + 1
        short_year = current_year % 100
        return f"{seq}-{competition_id}-{short_year:02d}"

    async def get_application_by_uuid(self, application_uuid: str, user: Optional[dict] = None) -> Application:
        """ Получение заявки по uuid """
        if user:
            result = await self.db.execute(
                select(Application).where(Application.uuid == application_uuid, Application.user_id == int(user["user_id"]))
            )
        else:
            result = await self.db.execute(select(Application).where(Application.uuid == application_uuid))

        application = result.scalar_one_or_none()

        if not application:
            raise HTTPException(status_code=404, detail="Application not found")

        # Добавляем объект конкурса к заявке
        competition = await self.get_competition_by_id(application.competition_id)
        application.competition = competition
        return application

    async def list_applications(self, user: dict, page: int = 1, limit: int = 20, search: str = None, competition_id: int = None) -> list[Application]:
        """ Получение списка заявок """
        query = select(Application).where(Application.is_active, Application.user_id == int(user["user_id"]))
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                or_(
                    Application.number.ilike(search_term),
                )
            )
        if competition_id:
            query = query.filter(Application.competition_id == competition_id)
        pagination = PaginationService(self.db, query, page, limit)
        result = await pagination.paginate()

        for application in result.get("results", []):
            competition = await self.get_competition_by_id(application.get("competition_id"))
            application["competition"] = competition

        return result

    async def create_application(self,user: dict, application: ApplicationCreate) -> Application:
        new_application = Application(
            **application.model_dump(exclude={"rules"}),
            number=await self.generate_number(application.competition_id),
            status=ApplicationStatusEnum.created.value,
            submission_datetime=datetime.utcnow(),
            user_id=int(user.get("user_id"))
        )

        self.db.add(new_application)
        try:
            await self.db.commit()
            await self.db.refresh(new_application)

            if application.rules:
                for rule in application.rules:
                    ar = ApplicationRule(
                        application_uuid=new_application.uuid,
                        text_ru=rule.text_ru,
                        text_ky=rule.text_ky,
                        is_agree=rule.is_agree
                    )
                    self.db.add(ar)
                await self.db.commit()

            history = ApplicationHistory(
                application_uuid=new_application.uuid,
                status=ApplicationStatusEnum.created.value
            )
            self.db.add(history)

            await self.db.commit()

            # Добавляем объект конкурса к новой заявке
            competition = await self.get_competition_by_id(new_application.competition_id)
            new_application.competition = competition
        except Exception as e:
            await self.db.rollback()
            raise HTTPException(status_code=409, detail=str(e))

        return new_application

    async def update_application(self, application_uuid: str, application: ApplicationUpdate) -> Application:
        """ Обновление заявки """
        update_application = await self.get_application_by_uuid(application_uuid)
        for var, value in application.model_dump().items():
            setattr(update_application, var, value)

        self.db.add(update_application)
        try:
            await self.db.commit()
            await self.db.refresh(update_application)

            # Добавляем объект конкурса к обновленной заявке
            competition = await self.get_competition_by_id(update_application.competition_id)
            update_application.competition = competition
        except Exception as e:
            await self.db.rollback()
            raise HTTPException(status_code=409, detail=str(e))

        return update_application

    async def delete_application(self, application_uuid: str):
        result = await self.db.execute(
            select(Application).where(Application.uuid == application_uuid)
        )
        application = result.scalar_one_or_none()

        if not application:
            raise HTTPException(status_code=404, detail="Application not found")

        application.is_active = False
        application.deleted_at = datetime.utcnow()
        application.deleted_by = None
        self.db.add(application)
        await self.db.commit()
