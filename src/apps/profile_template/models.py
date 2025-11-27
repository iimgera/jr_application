import enum
import uuid
from sqlalchemy import Column, String, Integer, Boolean, Date, Text, Enum
from sqlalchemy.orm import relationship

from src.apps.base_model import BaseAbstractModel

class GenderEnum(enum.Enum):
    male = "male"
    female = "female"


class Education(BaseAbstractModel):
    __tablename__ = "education"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    user_id = Column(Integer, nullable=False)
    university_id = Column(Integer, nullable=True)
    specialization_id = Column(Integer, nullable=True)
    study_form_id = Column(Integer, nullable=True)
    degree_id = Column(Integer, nullable=True)
    country_id = Column(Integer, nullable=True)
    city_id = Column(Integer, nullable=True)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    additional_info = Column(String(255), nullable=True)


class WorkActivity(BaseAbstractModel):
    __tablename__ = "work_activity"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    organization_name = Column(String(255), nullable=True)
    department_name = Column(String(255), nullable=True)
    user_id = Column(Integer, nullable=False)
    position_id = Column(Integer, nullable=False)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    actual_work = Column(Boolean, nullable=True)


class Certificate(BaseAbstractModel):
    __tablename__ = "certificate"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    user_id = Column(Integer, nullable=False)
    topic = Column(String(255), nullable=True)
    issued_by = Column(String(255), nullable=True)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    country_id = Column(Integer, nullable=True)
    city_id = Column(Integer, nullable=True)
    additional_info = Column(String(255), nullable=True)


class Reward(BaseAbstractModel):
    __tablename__ = "reward"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    user_id = Column(Integer, nullable=False)
    incentive_type = Column(String(255), nullable=True)
    issued_by = Column(String(255), nullable=True)
    date = Column(Date, nullable=True)
    country_id = Column(Integer, nullable=True)
    additional_info = Column(String(255), nullable=True)


class AcademicDegree(BaseAbstractModel):
    __tablename__ = "academic_degree"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    user_id = Column(Integer, nullable=False)
    qualification_degree_id = Column(Integer, nullable=True)  # FK to ref_app
    topic = Column(String(255), nullable=True)
    issued_by = Column(String(255), nullable=True)
    date = Column(Date, nullable=True)
    country_id = Column(Integer, nullable=True)  # FK to ref_app
    city_id = Column(Integer, nullable=True)  # FK to ref_app
    additional_info = Column(String(255), nullable=True)


class Relative(BaseAbstractModel):
    __tablename__ = "relative"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    pin = Column(String(255), nullable=True, unique=True)
    user_id = Column(Integer, nullable=False)
    citizenship_id = Column(Integer, nullable=True)
    first_name = Column(String(255), nullable=True)
    second_name = Column(String(255), nullable=True)
    last_name = Column(String(255), nullable=True)
    full_name = Column(String(255), nullable=True)
    birth_date = Column(Date, nullable=True)
    gender = Column(Enum(GenderEnum), nullable=True)
    employment_type_id = Column(Integer, nullable=True)
    relationship_type_id = Column(Integer, nullable=True)
    additional_info = Column(String(255), nullable=True)


class AttachmentEnum(enum.Enum):
    copy_of_diploma = "copy_of_diploma"  # копия диплома
    archive_report_from_university = "archive_report_from_university"  # архивная справка из университета
    copy_of_certificate = "copy_of_certificate"  # копия сертификата
    copy_of_academic_degree = "copy_of_academic_degree"  # копия ученого степени
    copy_of_reward = "copy_of_reward"  # копия награды


class Attachment(BaseAbstractModel):
    __tablename__ = "attachment"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    name_ru = Column(String(255), nullable=True)
    name_ky = Column(String(255), nullable=True)
    user_id = Column(Integer, nullable=False)
    attachment_type = Column(Enum(AttachmentEnum), nullable=True)
    model_type = Column(String(255), nullable=True)
    object_id = Column(String(255), nullable=True)
    bucket_name = Column(String(255), nullable=True)
    file_name = Column(String(500), nullable=True)
    file_path = Column(String(500), nullable=True)
    file_url = Column(String(500), nullable=True)


class Property(BaseAbstractModel):
    __tablename__ = "property"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    user_id = Column(Integer, nullable=False)
    pin = Column(String(255), nullable=True)
    property_type_id = Column(Integer, nullable=False)
    description = Column(Text, nullable=True)
    additional_info = Column(String(255), nullable=True)
