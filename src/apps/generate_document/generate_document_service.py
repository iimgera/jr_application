from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.apps.application.models import TemplateTypeEnum, GeneratedDocument, SignedDocument
from src.apps.generate_document.schema import CreateSignedDocumentSchema
from src.apps.generate_document.utils import TEMPLATE_MAP, env
from fastapi import HTTPException


class GenerateDocumentService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_document(self, application_uuid:str, template_type: TemplateTypeEnum, data: dict):
        if template_type not in TEMPLATE_MAP:
            raise HTTPException(status_code=404, detail="Template not found")

        stmt = select(GeneratedDocument).where(
            GeneratedDocument.application_uuid == application_uuid,
            GeneratedDocument.template_type == template_type
        )
        result = await self.db.execute(stmt)
        existing_doc = result.scalar_one_or_none()

        template_name = TEMPLATE_MAP[template_type]
        template = env.get_template(template_name)
        rendered_html = template.render(data)

        if existing_doc and not existing_doc.is_signed:
            existing_doc.data = data
            existing_doc.final_html = rendered_html
            await self.db.commit()
            await self.db.refresh(existing_doc)
            return existing_doc

        if not existing_doc:
            generate_doc = GeneratedDocument(
                application_uuid=application_uuid,
                template_type=template_type,
                data=data,
                final_html=rendered_html
            )
            self.db.add(generate_doc)
            await self.db.commit()
            await self.db.refresh(generate_doc)
            return generate_doc

        raise HTTPException(status_code=400, detail="Document already signed and cannot be modified.")


class SignedDocumentService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_signed_document(self, request: CreateSignedDocumentSchema):
        generated_doc = await self.db.get(GeneratedDocument, request.uuid)
        if not generated_doc:
            raise HTTPException(status_code=404, detail="Документ не найден")

        generated_doc.is_signed = True
        self.db.add(generated_doc)

        signed_doc = SignedDocument(
            signed_date=datetime.utcnow(),
            pin=str(request.signed_data.get("account_auth_response", {}).get("personIdnp")),
            timestamp=str(request.signed_data.get("timestamp")),
            sign_from_eds=request.signed_data.get("sign"),
            eds_signed_data=request.signed_data,
            generated_document_uuid=generated_doc.uuid,
            # user_uuid="..."  # Todo при необходимости — определить из токена или контекста
        )
        self.db.add(signed_doc)
        await self.db.commit()
        await self.db.refresh(signed_doc)
        return {"status": "OK", "signed_document_uuid": signed_doc.uuid}
