from fastapi import APIRouter, Depends, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from fastapi.responses import JSONResponse
from src.apps.attachment.service import FileService
from src.dependencies.database import get_db

router = APIRouter(tags=["Attachment API"])


@router.get("/public/attachments/{object_id}/{model_type}")
async def get_attachments(object_id: str, model_type: str, db: AsyncSession = Depends(get_db)):
    file_service = FileService(db)
    return await file_service.get_attachments(object_id, model_type)


@router.patch("/public/attachments/{object_name:path}")
async def update_attachments(object_name: str, file: UploadFile, db: AsyncSession = Depends(get_db)):
    file_service = FileService(db)
    await file_service.update_attachment(object_name, file)
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Attachment updated"})


@router.delete("/public/attachments/{object_name:path}")
async def delete_attachments(object_name: str, db: AsyncSession = Depends(get_db)):
    file_service = FileService(db)
    await file_service.delete_attachment(object_name)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content={"message": "Attachment deleted"})
