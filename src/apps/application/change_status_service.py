from typing import Type
from sqlalchemy.ext.asyncio import AsyncSession
from src.apps.application.models import Application, ApplicationHistory, ApplicationStatusEnum
from src.apps.application.status_transitions import ALLOWED_TRANSITIONS


class ChangeStatusService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.transitions = ALLOWED_TRANSITIONS

    async def change_status(self, application_uuid: str, new_status: ApplicationStatusEnum) -> Type[Application]:
        """ Изменяет статус заявки """
        application = await self.db.get(Application, application_uuid)
        if not application:
            raise ValueError(f"Application {application_uuid} not found")

        if not self.check(application.status, new_status):
            raise ValueError(f"Недопустимый переход: {application.status} → {new_status}")

        application.set_status(new_status)

        history = ApplicationHistory(application_uuid=application_uuid, status=new_status)
        self.db.add(history)

        await self.db.commit()
        await self.db.refresh(application)
        return application

    def check(self, old_status: ApplicationStatusEnum | None, new_status: ApplicationStatusEnum) -> bool:
        """Проверяет допустимость перехода"""
        allowed = self.transitions.get(old_status, [])
        return new_status in allowed
