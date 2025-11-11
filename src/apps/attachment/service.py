import json
from typing import Optional, Iterable, Dict, Any
import httpx
from fastapi import UploadFile, Form, HTTPException
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import status
from src.core.config import settings
from src.apps.profile_template.models import Attachment
from sqlalchemy.future import select
from typing import Type, TypeVar
from pydantic import BaseModel

T = TypeVar('T', bound=BaseModel)


def parse_form(model: Type[T]) -> callable:
    """
    Фабрика для создания зависимостей парсинга form data в Pydantic модели
    """

    def dependency(form_data: str = Form(..., description=f"JSON данные для {model.__name__}")) -> T:
        try:
            data = json.loads(form_data)
            return model(**data)
        except json.JSONDecodeError as e:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Invalid JSON format: {str(e)}"
            )
        except ValidationError as e:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Validation error: {e}"
            )

    return dependency


class FileStorageError(RuntimeError):
    pass


class FileService:
    def __init__(self, db: AsyncSession):
        self.db = db
        base = settings.FILE_STORAGE_URL.rstrip("/")
        self.headers = {
            "Authorization": f"Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9"
                             f".eyJzdWIiOiJtb2RlcmF0b3IiLCJyb2xlIjoxLCJ0eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzYyNzk0Nzk0fQ"
                             f".GpYVUdaOH61LY160NJE2OeabFT_RSAZw6XV3x9a8Q3Y"}
        self.upload_url = f"{base}/upload/test-judge-reserve"
        self.delete_url = f"{base}/delete/test-judge-reserve"
        self.update_url = f"{base}/update/test-judge-reserve"

    async def _upload_to_storage(self, file: UploadFile) -> Dict[str, Any]:
        file_bytes = await file.read()
        files = {
            "file": (
                file.filename,
                file_bytes,
            )
        }

        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(self.upload_url, files=files, headers=self.headers)

        if response.status_code != 200:
            raise FileStorageError(
                f"Storage responded {response.status_code}: {response.text[:300]}"
            )

        data = response.json()
        return {
            "bucket_name": data.get("bucket_name"),
            "file_name": data.get("file_name"),
            "object_name": data.get("object_name"),
            "url": data.get("url"),
        }

    async def _update_to_storage(self, object_name: str, file: UploadFile) -> Dict[str, Any]:
        file_bytes = await file.read()
        file = {
            "file": (
                file.filename,
                file_bytes,
            )
        }

        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(self.update_url, files=file, headers=self.headers,
                                         params={"object_name": object_name})

        if response.status_code != 200:
            raise FileStorageError(
                f"Storage responded {response.status_code}: {response.text[:300]}"
            )

        data = response.json()
        return {
            "bucket_name": data.get("bucket_name"),
            "file_name": data.get("file_name"),
            "object_name": data.get("object_name"),
            "url": data.get("url"),
        }

    async def _delete_from_storage(self, object_name: str):
        """ Удаляет файл из хранилища """
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.delete(f"{self.delete_url}", headers=self.headers,
                                           params={"object_name": object_name})

        if response.status_code != 200:
            raise FileStorageError(
                f"Storage responded {response.status_code}: {response.text[:300]}"
            )

    async def get_attachments(self, object_id: str, model_type: str):
        result = await self.db.execute(
            select(Attachment)
            .where(Attachment.object_id == object_id)
            .where(Attachment.model_type == model_type)
        )
        attachments = result.scalars().all()
        return attachments

    async def save_attachments(
            self,
            files: Iterable[UploadFile],
            *,
            user_id: Optional[int] = None,
            attachment_type_id: int,  # тип справочника (пример 1 - паспорт, 2 - свидетельство о рождении и тд)
            model_type: str,  # модель, к которой относится запись (пример "education", "work_activity")
            object_id: str,  # uuid
    ):

        """Сохраняет несколько файлов и создаёт Attachment-записи"""

        user_id = user_id or 0  # TODO: привязать к юзеру

        attachments = []
        try:
            for f in files:
                meta = await self._upload_to_storage(f)
                att = Attachment(
                    name_ru=f.filename,
                    name_ky=f.filename,
                    user_id=user_id,
                    attachment_type_id=attachment_type_id,
                    model_type=model_type,
                    object_id=object_id,
                    bucket_name=meta.get("bucket_name"),
                    file_name=meta.get("file_name"),
                    file_path=meta.get("object_name"),
                    file_url=meta.get("url"),
                )
                self.db.add(att)
                attachments.append(att)

            await self.db.flush()
            await self.db.commit()

            return attachments

        except Exception as e:
            await self.db.rollback()
            raise FileStorageError(f"Failed to save attachments: {e}")

    async def update_attachment(self, object_name: str, file: UploadFile):
        result = await self.db.execute(
            select(Attachment).where(Attachment.file_path == object_name)
        )
        attachment = result.scalar_one_or_none()

        if not attachment:
            raise HTTPException(status_code=404, detail="Attachment not found")

        try:
            await self._delete_from_storage(object_name)
        except Exception as e:
            raise FileStorageError(f"Failed to delete from storage: {e}")

        try:
            meta = await self._upload_to_storage(file)
            attachment.name_ru = file.filename
            attachment.name_ky = file.filename
            attachment.bucket_name = meta.get("bucket_name")
            attachment.file_name = meta.get("file_name")
            attachment.file_path = meta.get("object_name")
            attachment.file_url = meta.get("url")
            self.db.add(attachment)
            await self.db.commit()

        except Exception as e:
            raise FileStorageError(f"Failed to update attachment: {e}")

    async def delete_attachment(self, object_name: str):

        """
        Функция для удаления файла из хранилища
        пример object_name media/2025/11/68cde357-730c-459d-bc30-3bb81da97199.png
        """

        result = await self.db.execute(
            select(Attachment).where(Attachment.file_path == object_name)
        )
        attachment = result.scalar_one_or_none()

        if not attachment:
            raise HTTPException(status_code=404, detail="Attachment not found")

        try:
            await self._delete_from_storage(object_name)
        except Exception as e:
            raise FileStorageError(f"Failed to delete from storage: {e}")

        await self.db.delete(attachment)
        await self.db.commit()
