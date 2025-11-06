import uuid
from sqlalchemy import Column, DateTime, String, Integer
from src.apps.base_model import BaseAbstractModel


class Education(BaseAbstractModel):
    __tablename__ = "education"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    person_id = Column(Integer, nullable=True)
    university_id = Column(Integer, nullable=True)
    specialization_id = Column(Integer, nullable=True)
    degree_id = Column(Integer, nullable=True)
    country_id = Column(Integer, nullable=True)
    city_id = Column(Integer, nullable=True)
    start_date = Column(DateTime(timezone=False), nullable=True)
    end_date = Column(DateTime(timezone=False), nullable=True)
    additional_info = Column(String(255), nullable=True)


class Certificate(BaseAbstractModel):
    __tablename__ = "certificate"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    person_id = Column(Integer, nullable=True)
    topic = Column(String(255), nullable=True)
    issued_by = Column(String(255), nullable=True)
    start_date = Column(DateTime(timezone=False), nullable=True)
    end_date = Column(DateTime(timezone=False), nullable=True)
    country_id = Column(Integer, nullable=True)
    city_id = Column(Integer, nullable=True)
    additional_info = Column(String(255), nullable=True)
