from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from src.apps.application.models import TemplateTypeEnum, GenerateDocument, SignedDocument
from src.apps.generate_document.schema import CreateSignedDocumentSchema
from src.apps.generate_document.utils import TEMPLATE_MAP, env
from fastapi import HTTPException


class GenerateDocumentService:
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

        return generate_doc


class SignedDocumentService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_signed_document(self, request: CreateSignedDocumentSchema):
        generate_doc = await self.db.get(GenerateDocument, request.uuid)
        if not generate_doc:
            raise HTTPException(status_code=404, detail="Документ не найден")

        signed_doc = SignedDocument(
            signed_date=datetime.utcnow(),
            pin=str(request.signed_data.get("account_auth_response", {}).get("personIdnp")),
            timestamp=str(request.signed_data.get("timestamp")),
            sign_from_eds=request.signed_data.get("sign"),
            eds_signed_data=request.signed_data,
            generate_document_uuid=generate_doc.uuid,
            # user_uuid="..."  # при необходимости — определить из токена или контекста
        )

        self.db.add(signed_doc)
        await self.db.commit()
        await self.db.refresh(signed_doc)
        return {"status": "OK", "signed_document_uuid": signed_doc.uuid}
