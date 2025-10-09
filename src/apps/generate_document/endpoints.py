import hashlib

from fastapi import Depends, APIRouter, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from starlette.responses import HTMLResponse
from src.apps.application.models import TemplateTypeEnum, GeneratedDocument
from src.apps.generate_document.generate_document_service import GenerateDocumentService, SignedDocumentService
from src.apps.generate_document.schema import GeneratedDocumentResponse, GeneratedDocumentRequest, CreateSignedDocumentSchema
from src.dependencies.database import get_db


generate_doc_router = APIRouter()

@generate_doc_router.post("/public/generate_document", response_model=GeneratedDocumentResponse, tags=["Public API"])
async def generate_document(
        request: GeneratedDocumentRequest,
        db: AsyncSession = Depends(get_db)
):
    service = GenerateDocumentService(db)
    generate_doc = await service.generate_document(
        request.application_uuid,
        request.template_type,
        request.data)
    return generate_doc


@generate_doc_router.get("/public/generate_document/hash", tags=["Public API"])
async def generate_document_hash(
        uuid: str,
        db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(GeneratedDocument).where(GeneratedDocument.uuid == uuid))
    document = result.scalars().first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    if not document.final_html:
        raise HTTPException(status_code=400, detail="Document HTML is empty")

    html_bytes = document.final_html.encode("utf-8")
    hash_hex = hashlib.sha256(html_bytes).hexdigest()

    return {"uuid": uuid, "hash": hash_hex}


@generate_doc_router.post("/private/create_signed_document", tags=["Private API"])
async def create_signed_document(request: CreateSignedDocumentSchema, db: AsyncSession = Depends(get_db)):
    service = SignedDocumentService(db)
    return await service.create_signed_document(request)


@generate_doc_router.get("/public/get_generated_document_sign/{uuid}", response_model=dict, tags=["Public API"])
async def get_generated_document_sign(uuid: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(GeneratedDocument)
        .where(GeneratedDocument.uuid == uuid)
        .options(selectinload(GeneratedDocument.signed_document)))
    doc: GeneratedDocument = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    response = {
        "uuid": doc.uuid,
        "template_type": doc.template_type.name,
        "sign": doc.sign
    }
    return response