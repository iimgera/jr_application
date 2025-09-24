from sqlalchemy.ext.asyncio import AsyncSession
from src.apps.application.models import TemplateTypeEnum, GenerateDocument
from src.apps.generate_document.utils import TEMPLATE_MAP, env
from fastapi import HTTPException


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
