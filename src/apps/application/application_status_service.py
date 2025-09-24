from sqlalchemy.ext.asyncio import AsyncSession
from src.apps.application.models import Application


class ApplicationStatusService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def validate(self, application: Application) -> bool:
        # if application.status == ApplicationStatusEnum.CREATED:
        #     return True
        # return False
        pass
