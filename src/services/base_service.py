from typing import Type, Any, Optional, List
from fastapi import HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from src.apps.attachment.service import FileService
from src.database.base import Base
from sqlalchemy.inspection import inspect
from sqlalchemy.orm import selectinload
import logging


# logger = logging.getLogger(__name__)


class BaseService:
    """
    Базовый сервис для CRUD операций без валидации владельца.
    Используется для справочников и публичных данных.
    """

    def __init__(self, db: AsyncSession, model: Type[Base] = None, user: dict = None):
        self.db = db
        self.model = model
        self.user = user

    async def get_by_id(self, item_uuid: str) -> Base:
        """
        Получение объекта по UUID

        Args:
            item_uuid: UUID объекта

        Returns:
            Объект модели

        Raises:
            HTTPException: Если объект не найден
        """
        obj = await self.db.get(self.model, item_uuid)
        if not obj:
            raise HTTPException(
                status_code=404,
                detail=f"{self.model.__name__} with uuid={item_uuid} not found"
            )
        return obj

    async def get_all(
            self,
            search: str = None,
            page: int = 1,
            limit: int = 20,
            **filters
    ):
        """
        Получение всех записей с фильтрацией

        Args:
            search: Поисковая строка
            page: Номер страницы
            limit: Количество записей на странице
            **filters: Дополнительные фильтры (field=value)

        Returns:
            SQLAlchemy query object
        """
        query = select(self.model).where(self.model.is_active)

        # Предзагрузка связанных моделей для избежания N+1
        mapper = inspect(self.model)
        for rel in mapper.relationships:
            query = query.options(selectinload(getattr(self.model, rel.key)))

        # Применяем фильтры
        for field, value in filters.items():
            if value is not None and hasattr(self.model, field):
                query = query.where(getattr(self.model, field) == value)

        # Поиск по текстовым полям
        if search:
            # Проверяем наличие полей для поиска
            search_fields = []
            for field_name in ['text_ru', 'text_ky']:
                if hasattr(self.model, field_name):
                    search_fields.append(getattr(self.model, field_name).ilike(f"%{search}%"))

            if search_fields:
                from sqlalchemy import or_
                query = query.where(or_(*search_fields))

        return query.order_by(self.model.created_at.desc())

    async def create_item(self, data: Any) -> Base:
        """
        Создание новой записи

        Args:
            data: Pydantic схема с данными

        Returns:
            Созданный объект

        Raises:
            HTTPException: При ошибке создания
        """
        try:
            data_dict = data.model_dump()
            # Автоматически добавляем created_by если есть user
            if self.user and hasattr(self.model, 'created_by'):
                data_dict['created_by'] = str(self.user.get('id'))

            obj = self.model(**data_dict)
            self.db.add(obj)
            await self.db.commit()
            await self.db.refresh(obj)
            # logger.info(f"Created {self.model.__name__} with uuid={obj.uuid}")
            return obj
        except Exception as e:
            await self.db.rollback()
            # logger.error(f"Error creating {self.model.__name__}: {e}")
            raise HTTPException(
                status_code=400,
                detail=f"Failed to create {self.model.__name__}: {str(e)}"
            )

    async def update_item(self, item_uuid: str, data: Any) -> Base:
        """
        Обновление записи

        Args:
            item_uuid: UUID объекта
            data: Pydantic схема с новыми данными

        Returns:
            Обновленный объект

        Raises:
            HTTPException: Если объект не найден или ошибка обновления
        """
        obj = await self.get_by_id(item_uuid)

        update_data = data.model_dump(exclude_unset=True)
        if not update_data:
            raise HTTPException(
                status_code=400,
                detail="No data provided for update"
            )

        # Автоматически добавляем updated_by если есть user
        if self.user and hasattr(obj, 'updated_by'):
            update_data['updated_by'] = str(self.user.get('id'))

        try:
            for key, value in update_data.items():
                if hasattr(obj, key):
                    setattr(obj, key, value)

            await self.db.commit()
            await self.db.refresh(obj)
            # logger.info(f"Updated {self.model.__name__} with uuid={item_uuid}")
            return obj
        except Exception as e:
            await self.db.rollback()
            # logger.error(f"Error updating {self.model.__name__}: {e}")
            raise HTTPException(
                status_code=400,
                detail=f"Failed to update {self.model.__name__}: {str(e)}"
            )

    async def soft_delete(self, item_uuid: str) -> Base:
        """
        Мягкое удаление записи

        Args:
            item_uuid: UUID объекта

        Returns:
            Удаленный объект
        """
        obj = await self.get_by_id(item_uuid)

        try:
            # Автоматически добавляем deleted_by если есть user
            user_id = None
            if self.user:
                user_id = str(self.user.get('id'))
            obj.soft_delete(user_id=user_id)
            await self.db.commit()
            await self.db.refresh(obj)
            # logger.info(f"Soft deleted {self.model.__name__} with uuid={item_uuid}")
            return obj
        except Exception as e:
            await self.db.rollback()
            # logger.error(f"Error deleting {self.model.__name__}: {e}")
            raise HTTPException(
                status_code=400,
                detail=f"Failed to delete {self.model.__name__}"
            )

    async def save_attachments(self, obj: Base, model_type: str, files: Optional[List[UploadFile]] = File(None)):
        if not self.user:
            raise HTTPException(
                status_code=401,
                detail="User authentication required"
            )
        file_service = FileService(self.db, self.user.get("token"))

        await file_service.save_attachments(
            files=files,
            model_type=model_type,
            user_id=int(self.user.get("id")),
            object_id=obj.uuid
        )

    async def save_attachment(self, obj: Base, model_type: str, attachment_type: str, file: Optional[UploadFile] = File(None)):
        if not self.user:
            raise HTTPException(
                status_code=401,
                detail="User authentication required"
            )
        file_service = FileService(self.db, self.user.get("token"))

        await file_service.save_attachment(
            file=file,
            model_type=model_type,
            user_id=int(self.user.get("id")),
            object_id=obj.uuid,
            attachment_type=attachment_type,
        )


class ProfileService(BaseService):
    """
    Сервис для моделей профиля с прямым user_id.
    Добавляет валидацию владельца ресурса.

    Используется для: Education, WorkActivity, Certificate, Reward, Relative, etc.
    """

    def __init__(self, db: AsyncSession, model: Type[Base], user: dict = None):
        super().__init__(db, model)
        self.user = user

    def _validate_ownership(self, obj: Base) -> None:
        """
        Проверка что пользователь владеет ресурсом

        Args:
            obj: Объект модели

        Raises:
            HTTPException: Если пользователь не владелец
        """
        if not self.user:
            raise HTTPException(
                status_code=401,
                detail="User authentication required"
            )

        if not hasattr(obj, 'user_id'):
            raise ValueError(f"Model {self.model.__name__} doesn't have user_id field")

        user_id = int(self.user.get('id'))
        if obj.user_id != user_id:
            raise HTTPException(
                status_code=403,
                detail=f"Access denied. You don't own this {self.model.__name__}"
            )

    async def get_by_id(self, item_uuid: str, validate_owner: bool = True) -> Base:
        """
        Получение объекта с проверкой владельца

        Args:
            item_uuid: UUID объекта
            validate_owner: Проверять ли владельца

        Returns:
            Объект модели
        """
        obj = await super().get_by_id(item_uuid)

        if validate_owner:
            self._validate_ownership(obj)

        return obj

    async def get_all(
            self,
            search: str = None,
            page: int = 1,
            limit: int = 20,
            **filters
    ):
        """
        Получение всех записей пользователя
        Автоматически фильтрует по user_id
        """
        if self.user:
            filters['user_id'] = int(self.user.get('id'))

        return await super().get_all(search, page, limit, **filters)

    async def create_item(self, data: Any) -> Base:
        """
        Создание записи с автоматической привязкой к пользователю

        Args:
            data: Pydantic схема с данными

        Returns:
            Созданный объект
        """
        if not self.user:
            raise HTTPException(
                status_code=401,
                detail="User authentication required"
            )

        # Автоматически добавляем user_id и поля аудита
        data_dict = data.model_dump()
        user_id = int(self.user.get('id'))
        data_dict['user_id'] = user_id
        data_dict['created_by'] = str(user_id)

        try:
            obj = self.model(**data_dict)
            self.db.add(obj)
            await self.db.commit()
            await self.db.refresh(obj)
            # logger.info(f"User {self.user_id} created {self.model.__name__} with uuid={obj.uuid}")
            return obj
        except Exception as e:
            await self.db.rollback()
            # logger.error(f"Error creating {self.model.__name__} for user {self.user_id}: {e}")
            raise HTTPException(
                status_code=400,
                detail=f"Failed to create {self.model.__name__}: {str(e)}"
            )

    async def update_item(self, item_uuid: str, data: Any) -> Base:
        """
        Обновление с проверкой владельца
        """
        obj = await self.get_by_id(item_uuid, validate_owner=True)

        update_data = data.model_dump(exclude_unset=True)
        if not update_data:
            raise HTTPException(
                status_code=400,
                detail="No data provided for update"
            )

        # Запрещаем изменение user_id
        update_data.pop('user_id', None)

        # Автоматически добавляем updated_by
        if self.user:
            user_id = int(self.user.get('id'))
            update_data['updated_by'] = str(user_id)

        try:
            for key, value in update_data.items():
                if hasattr(obj, key):
                    setattr(obj, key, value)

            await self.db.commit()
            await self.db.refresh(obj)
            # logger.info(f"User {self.user_id} updated {self.model.__name__} with uuid={item_uuid}")
            return obj
        except Exception as e:
            await self.db.rollback()
            # logger.error(f"Error updating {self.model.__name__}: {e}")
            raise HTTPException(
                status_code=400,
                detail=f"Failed to update {self.model.__name__}: {str(e)}"
            )

    async def soft_delete(self, item_uuid: str) -> Base:
        """
        Удаление с проверкой владельца
        """
        obj = await self.get_by_id(item_uuid, validate_owner=True)

        try:
            # Автоматически добавляем deleted_by
            user_id = None
            if self.user:
                user_id = str(self.user.get('id'))
            obj.soft_delete(user_id=user_id)
            await self.db.commit()
            await self.db.refresh(obj)
            # logger.info(f"User {self.user_id} deleted {self.model.__name__} with uuid={item_uuid}")
            return obj
        except Exception as e:
            await self.db.rollback()
            # logger.error(f"Error deleting {self.model.__name__}: {e}")
            raise HTTPException(
                status_code=400,
                detail=f"Failed to delete {self.model.__name__}"
            )


class ApplicationChildService(BaseService):
    """
    Сервис для моделей связанных с Application через application_uuid.
    Добавляет валидацию через Application.user_id.

    Используется для: ApplicationEducation, ApplicationWorkActivity, etc.
    """

    def __init__(
            self,
            db: AsyncSession,
            model: Type[Base],
            user: dict = None
    ):
        super().__init__(db, model)
        self.user = user

    async def _get_application(self, application_uuid: str):
        """
        Получение Application для проверки владельца

        Args:
            application_uuid: UUID заявки

        Returns:
            Application объект
        """
        from src.apps.application.models import Application

        result = await self.db.execute(
            select(Application).where(Application.uuid == application_uuid)
        )
        application = result.scalar_one_or_none()

        if not application:
            raise HTTPException(
                status_code=404,
                detail=f"Application {application_uuid} not found"
            )

        return application

    async def _validate_ownership(self, obj: Base) -> None:
        """
        Проверка что пользователь владеет Application

        Args:
            obj: Объект дочерней модели (ApplicationEducation, etc.)

        Raises:
            HTTPException: Если пользователь не владелец
        """
        if not self.user:
            raise HTTPException(
                status_code=401,
                detail="User authentication required"
            )

        if not hasattr(obj, 'application_uuid'):
            raise ValueError(
                f"Model {self.model.__name__} doesn't have application_uuid field"
            )

        application = await self._get_application(obj.application_uuid)

        if application.user_id != int(self.user['id']):
            raise HTTPException(
                status_code=403,
                detail=f"Access denied. You don't own this application"
            )

    async def get_by_id(self, item_uuid: str, validate_owner: bool = True) -> Base:
        """
        Получение объекта с проверкой владельца через Application
        """
        obj = await super().get_by_id(item_uuid)

        if validate_owner:
            await self._validate_ownership(obj)

        return obj

    async def get_all_by_application(
            self,
            application_uuid: str,
            validate_owner: bool = True
    ):
        """
        Получение всех записей для конкретной Application

        Args:
            application_uuid: UUID заявки
            validate_owner: Проверять ли владельца

        Returns:
            Query объект для дальнейшей обработки
        """
        if validate_owner:
            # Проверяем что пользователь владеет application
            application = await self._get_application(application_uuid)
            if application.user_id != int(self.user['id']):
                raise HTTPException(
                    status_code=403,
                    detail="Access denied"
                )

        query = select(self.model).where(self.model.application_uuid == application_uuid).where(
            self.model.is_active).order_by(self.model.created_at.desc())

        return query

    async def create_item(self, data: Any, application_uuid: str) -> Base:
        """
        Создание записи с привязкой к Application

        Args:
            data: Pydantic схема с данными
            application_uuid: UUID заявки

        Returns:
            Созданный объект
        """
        # Проверяем что пользователь владеет application
        application = await self._get_application(application_uuid)

        if self.user and application.user_id != int(self.user['id']):
            raise HTTPException(
                status_code=403,
                detail="Access denied"
            )

        data_dict = data.model_dump()
        data_dict['application_uuid'] = application_uuid

        try:
            obj = self.model(**data_dict)
            self.db.add(obj)
            await self.db.commit()
            await self.db.refresh(obj)
            # logger.info(
            #     f"User {self.user_id} created {self.model.__name__} "
            #     f"for application {application_uuid}"
            # )
            return obj
        except Exception as e:
            await self.db.rollback()
            # logger.error(f"Error creating {self.model.__name__}: {e}")
            raise HTTPException(
                status_code=400,
                detail=f"Failed to create {self.model.__name__}: {str(e)}"
            )

    async def update_item(self, item_uuid: str, data: Any) -> Base:
        """
        Обновление с проверкой владельца через Application
        """
        obj = await self.get_by_id(item_uuid, validate_owner=True)

        update_data = data.model_dump(exclude_unset=True)
        if not update_data:
            raise HTTPException(
                status_code=400,
                detail="No data provided for update"
            )

        # Запрещаем изменение application_uuid
        update_data.pop('application_uuid', None)

        try:
            for key, value in update_data.items():
                if hasattr(obj, key):
                    setattr(obj, key, value)

            await self.db.commit()
            await self.db.refresh(obj)
            # logger.info(f"Updated {self.model.__name__} with uuid={item_uuid}")
            return obj
        except Exception as e:
            await self.db.rollback()
            # logger.error(f"Error updating {self.model.__name__}: {e}")
            raise HTTPException(
                status_code=400,
                detail=f"Failed to update {self.model.__name__}: {str(e)}"
            )

    async def soft_delete(self, item_uuid: str) -> Base:
        """
        Удаление с проверкой владельца через Application
        """
        obj = await self.get_by_id(item_uuid, validate_owner=True)

        try:
            obj.soft_delete()
            await self.db.commit()
            await self.db.refresh(obj)
            # logger.info(f"Deleted {self.model.__name__} with uuid={item_uuid}")
            return obj
        except Exception as e:
            await self.db.rollback()
            # logger.error(f"Error deleting {self.model.__name__}: {e}")
            raise HTTPException(
                status_code=400,
                detail=f"Failed to delete {self.model.__name__}"
            )
