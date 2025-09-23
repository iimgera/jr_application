from pathlib import Path
from jinja2 import Environment, select_autoescape, FileSystemLoader
from sqlalchemy.ext.asyncio import AsyncSession
from src.apps.application.models import Application, TemplateTypeEnum


class ApplicationStatusService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def validate(self, application: Application) -> bool:
        # if application.status == ApplicationStatusEnum.CREATED:
        #     return True
        # return False
        pass


TEMPLATE_MAP = {
    TemplateTypeEnum.application_template: "application_template.html"
}

TEMPLATES_DIR = Path(__file__).resolve().parents[2] / "templates"

env = Environment(
    loader=FileSystemLoader(TEMPLATES_DIR),
    autoescape=select_autoescape(["html", "xml"])
)