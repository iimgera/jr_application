from src.database.base import Base
from sqlalchemy import Column, DateTime, String, Boolean, func
from datetime import datetime


class BaseAbstractModel(Base):
    """ Базовый абстрактный класс модели """
    __abstract__ = True

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    created_by = Column(String(255), nullable=True)
    updated_by = Column(String(255), nullable=True)
    deleted_by = Column(String(255), nullable=True)

    is_active = Column(Boolean, nullable=False, default=True)

    def soft_delete(self, user_id: str | None = None):
        """Помечает запись удалённой (is_active=False, deleted_at, deleted_by)"""
        self.is_active = False
        self.deleted_at = datetime.utcnow()
        self.deleted_by = user_id
