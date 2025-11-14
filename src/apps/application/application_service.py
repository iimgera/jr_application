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

    async def get_application_by_uuid(self, application_uuid: str) -> Application:
        """ Получение заявки по uuid """
        result = await self.db.execute(select(Application).where(Application.uuid == application_uuid))
        return result.scalar_one_or_none()

    async def list_applications(self, page: int = 1, limit: int = 20, search: str = None, competition_id: int = None) -> list[Application]:
        """ Получение списка заявок """
        query = select(Application).where(Application.is_active)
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
        return await pagination.paginate()

    async def create_application(self, application: ApplicationCreate) -> Application:
        new_application = Application(
            **application.model_dump(exclude={"rules"}),
            number=await self.generate_number(application.competition_id),
            status=ApplicationStatusEnum.created.value,
            submission_datetime=datetime.utcnow()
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
