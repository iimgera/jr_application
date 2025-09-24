from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.responses import HTMLResponse
from src.apps.application.endpoints import router
from src.apps.application.models import TemplateTypeEnum
from src.apps.generate_document.generate_document_service import GenerateDocService
from src.dependencies.database import get_db


@router.post("/public/generate_document", tags=["Public API"])
async def generate_document(
        template_type: TemplateTypeEnum,
        data: dict,
        db: AsyncSession = Depends(get_db)
):
    service = GenerateDocService(db)
    html = await service.generate_document(template_type, data)
    return HTMLResponse(content=html, status_code=200)
