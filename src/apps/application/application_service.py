import random

from fastapi import HTTPException
from sqlalchemy import or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from src.apps.application.models import Application, ApplicationStatusEnum, ApplicationHistory, GenerateDocument, \
    TemplateTypeEnum
from src.apps.application.schemas import ApplicationCreate, ApplicationUpdate
from src.apps.application.utils import TEMPLATE_MAP, env
from fastapi.responses import HTMLResponse
from src.services.pagination import PaginationService


class ApplicationService:
    def __init__(self, db: AsyncSession):
        self.db = db

    # TODO : Создать генерацию номера
    @staticmethod
    def generate_number() -> str:
        return str(random.randint(1000, 9999))

    async def get_application_by_uuid(self, application_uuid: str) -> Application:
        """ Получение заявки по uuid """
        result = await self.db.execute(select(Application).where(Application.uuid == application_uuid))
        return result.scalar_one_or_none()

    async def list_applications(self, page: int = 1, limit: int = 20, search: str = None) -> list[Application]:
        """ Получение списка заявок """
        query = select(Application)
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                or_(
                    Application.number.ilike(search_term),
                )
            )
        pagination = PaginationService(self.db, query, page, limit)
        return await pagination.paginate()

    async def create_application(self, application: ApplicationCreate) -> Application:
        """Создание заявки"""
        new_application = Application(
            **application.model_dump(),
            number=self.generate_number(),
            status=ApplicationStatusEnum.created.value  # сохраняем строку
        )

        self.db.add(new_application)
        try:
            await self.db.commit()
            await self.db.refresh(new_application)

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


class GenerateDocService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_document(self, template_type: TemplateTypeEnum, data: dict):
        if template_type not in TEMPLATE_MAP:
            raise HTTPException(status_code=404, detail="Template not found")

        template_name = TEMPLATE_MAP[template_type]
        template = env.get_template(template_name)
        rendered_html = template.render(data)

        generate_doc = GenerateDocument(
            template_type=template_type,
            data=data,
            final_html=rendered_html
        )
        self.db.add(generate_doc)
        await self.db.commit()
        await self.db.refresh(generate_doc)

        return rendered_html