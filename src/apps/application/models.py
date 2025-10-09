import enum
from sqlalchemy import Column, DateTime, String, Boolean, Enum, func, Integer, Date, JSON, ForeignKey, Table, Text, \
    UniqueConstraint
from datetime import datetime
import uuid
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship

from src.database.base import Base


class LanguageEnum(enum.Enum):
    """ Языки заявки """
    ky = "ky"
    ru = "ru"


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


class ApplicationStatusEnum(enum.Enum):
    """ Статусы заявки """
    created = "created"
    sent_for_review = "sent_for_review"
    accepted_for_consideration = "accepted_for_consideration"
    rework_required = "rework_required"
    rejected = "rejected"
    admitted_to_test = "admitted_to_test"


class Application(BaseAbstractModel):
    """ Модель заявки """
    __tablename__ = "application"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    number = Column(String(255), nullable=False, unique=True)
    status = Column(Enum(ApplicationStatusEnum), nullable=True)
    submission_datetime = Column(DateTime(timezone=False), nullable=False)
    language = Column(Enum(LanguageEnum), nullable=False)
    competition_id = Column(Integer, nullable=False)

    speaker = relationship("ApplicationSpeaker", back_populates="application")
    history = relationship("ApplicationHistory", back_populates="application")
    rule = relationship("ApplicationRule", back_populates="application")
    paper = relationship("ApplicationPaper", back_populates="application")
    reward = relationship("ApplicationReward", back_populates="application")
    education = relationship("ApplicationEducation", back_populates="application")
    work_activity = relationship("ApplicationWorkActivity", back_populates="application")
    certificate = relationship("ApplicationCertificate", back_populates="application")
    academic_degree = relationship("ApplicationAcademicDegree", back_populates="application")
    applicant = relationship("ApplicationApplicant", back_populates="application")
    property = relationship("ApplicationProperty", back_populates="application")
    question = relationship("ApplicationQuestion", back_populates="application")
    answer = relationship("ApplicationAnswer", back_populates="application")
    relative = relationship("ApplicationRelative", back_populates="application")
    attachment = relationship("ApplicationAttachment", back_populates="application")
    generated_documents = relationship("GeneratedDocument", back_populates="application")

    def set_status(self, status: ApplicationStatusEnum | str) -> None:
        """
        Устанавливает статус в памяти, не сохраняет в БД.
        Сервис, который вызывает этот метод, должен сделать commit() и refresh().
        """
        # Нормализуем вход к строке (если используются Enum)
        if isinstance(status, ApplicationStatusEnum):
            status_value = status.value
        else:
            status_value = status

        self.status = status_value
        self.updated_at = datetime.utcnow()


class ApplicationHistory(BaseAbstractModel):
    """ Модель истории заявки """
    __tablename__ = "application_history"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    application_uuid = Column(String(255), ForeignKey("application.uuid"), nullable=False)
    status = Column(Enum(ApplicationStatusEnum), nullable=False)
    comment = Column(String(255), nullable=True)

    application = relationship("Application", back_populates="history")


class ApplicationRule(BaseAbstractModel):
    """ Модель правил заявки """
    __tablename__ = "application_rule"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    application_uuid = Column(String(255), ForeignKey("application.uuid"), nullable=False)
    text_ru = Column(String(255), nullable=True)
    text_ky = Column(String(255), nullable=True)
    is_agree = Column(Boolean, nullable=True)

    application = relationship("Application", back_populates="rule")


class ApplicationPaper(BaseAbstractModel):
    __tablename__ = "application_paper"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    application_uuid = Column(String(255), ForeignKey("application.uuid"), nullable=False)
    text_ru = Column(String(255), nullable=True)
    text_ky = Column(String(255), nullable=True)

    application = relationship("Application", back_populates="paper")


# class SignedDocument(BaseAbstractModel):
#     __tablename__ = "signed_document"
#
#     uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
#     application_uuid = Column(String(255), ForeignKey("application.uuid"), nullable=False)
#     model_type = Column(String(255), nullable=True)  # ?
#     object_id = Column(Integer, nullable=True)
#
#     application = relationship("Application", back_populates="signed_document")


class ApplicationApplicant(BaseAbstractModel):
    __tablename__ = "application_applicant"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    application_uuid = Column(String(255), ForeignKey("application.uuid"), nullable=False)
    pin = Column(String(14), nullable=False)
    citizenship_id = Column(Integer, nullable=True)  # FK to ref_app
    first_name = Column(String(255), nullable=True)
    second_name = Column(String(255), nullable=True)
    last_name = Column(String(255), nullable=True)
    full_name = Column(String(255), nullable=True)
    birth_date = Column(DateTime(timezone=False), nullable=True)
    email = Column(Integer, nullable=True)
    gender_id = Column(Integer, nullable=True)  # FK to ref_app
    phone = Column(String(20), nullable=True)
    registered_address = Column(String(255), nullable=True)
    actual_address = Column(String(255), nullable=True)
    additional_info = Column(String(255), nullable=True)
    additional_email = Column(String(255), nullable=True)
    additional_phone = Column(String(20), nullable=True)

    application = relationship("Application", back_populates="applicant")
    signed_documents = relationship("SignedDocument", back_populates="user")


class ApplicationEducation(BaseAbstractModel):
    __tablename__ = "application_education"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    application_uuid = Column(String(255), ForeignKey("application.uuid"), nullable=False)
    university_id = Column(Integer, nullable=True)  # FK to ref_app
    specialization_id = Column(Integer, nullable=True)  # FK to ref_app
    degree_id = Column(Integer, nullable=True)  # FK to ref_app
    country_id = Column(Integer, nullable=True)  # FK to ref_app
    city_id = Column(Integer, nullable=True)  # FK to ref_app
    start_date = Column(DateTime(timezone=False), nullable=True)
    end_date = Column(DateTime(timezone=False), nullable=True)
    additional_info = Column(String(255), nullable=True)

    application = relationship("Application", back_populates="education")


class ApplicationWorkActivity(BaseAbstractModel):
    __tablename__ = "application_work_activity"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    application_uuid = Column(String(255), ForeignKey("application.uuid"), nullable=False)
    organization_name = Column(String(255), nullable=True)
    position_id = Column(Integer, nullable=False)  # FK to ref_app
    start_date = Column(DateTime(timezone=False), nullable=True)  # от себя добавил
    end_date = Column(DateTime(timezone=False), nullable=True)  # от себя добавил
    actual_work = Column(Boolean, nullable=True)

    application = relationship("Application", back_populates="work_activity")


class ApplicationCertificate(BaseAbstractModel):
    __tablename__ = "application_certificate"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    application_uuid = Column(String(255), ForeignKey("application.uuid"), nullable=False)
    topic = Column(String(255), nullable=True)
    issued_by = Column(String(255), nullable=True)
    start_date = Column(DateTime(timezone=False), nullable=True)
    end_date = Column(DateTime(timezone=False), nullable=True)
    country_id = Column(Integer, nullable=True)  # FK to ref_app
    city_id = Column(Integer, nullable=True)  # FK to ref_app
    additional_info = Column(String(255), nullable=True)

    application = relationship("Application", back_populates="certificate")


class ApplicationReward(BaseAbstractModel):
    __tablename__ = "application_rewards"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    application_uuid = Column(String(255), ForeignKey("application.uuid"), nullable=False)
    incentive_type = Column(Integer, nullable=True)  # FK to incentive_type?
    issued_by = Column(String(255), nullable=True)
    date = Column(DateTime(timezone=False), nullable=True)
    country_id = Column(Integer, nullable=True)  # FK to ref_app
    city_id = Column(Integer, nullable=True)  # FK to ref_app
    additional_info = Column(String(255), nullable=True)

    application = relationship("Application", back_populates="reward")


class ApplicationAcademicDegree(BaseAbstractModel):
    __tablename__ = "application_academic_degree"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    application_uuid = Column(String(255), ForeignKey("application.uuid"), nullable=False)
    qualification_degree_id = Column(Integer, nullable=True)  # FK to ref_app
    topic = Column(String(255), nullable=True)
    issued_by = Column(String(255), nullable=True)
    date = Column(DateTime(timezone=False), nullable=True)
    country_id = Column(Integer, nullable=True)  # FK to ref_app
    city_id = Column(Integer, nullable=True)  # FK to ref_app
    additional_info = Column(String(255), nullable=True)

    application = relationship("Application", back_populates="academic_degree")


class ApplicationRelative(BaseAbstractModel):
    __tablename__ = "application_relative"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    application_uuid = Column(String(255), ForeignKey("application.uuid"), nullable=False)
    pin = Column(String(255), nullable=True)
    citizenship_id = Column(Integer, nullable=True)  # FK to ref_app
    first_name = Column(String(255), nullable=True)
    second_name = Column(String(255), nullable=True)
    last_name = Column(String(255), nullable=True)
    full_name = Column(String(255), nullable=True)
    gender_id = Column(Integer, nullable=True)  # FK to ref_app
    employment_type_id = Column(Integer, nullable=True)  # FK to ref_app
    relationship_type_id = Column(Integer, nullable=True)  # FK to ref_app
    additional_info = Column(String(255), nullable=True)

    application = relationship("Application", back_populates="relative")


class ApplicationProperty(BaseAbstractModel):
    __tablename__ = "application_property"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    application_uuid = Column(String(255), ForeignKey("application.uuid"), nullable=False)
    pin = Column(String(255), nullable=True)
    property_type_id = Column(Integer, nullable=True)  # FK to ref_app
    description = Column(JSON, nullable=True)
    additional_info = Column(String(255), nullable=True)

    application = relationship("Application", back_populates="property")


class ApplicationQuestion(BaseAbstractModel):
    __tablename__ = "application_question"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    application_uuid = Column(String(255), ForeignKey("application.uuid"), nullable=False)
    text_ru = Column(String(500), nullable=False)
    text_ky = Column(String(500), nullable=False)

    application = relationship("Application", back_populates="question")
    answer = relationship("ApplicationAnswer", back_populates="application_question")


class ApplicationAnswer(BaseAbstractModel):
    __tablename__ = "application_answer"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    application_uuid = Column(String(255), ForeignKey("application.uuid"), nullable=False)
    application_question_uuid = Column(String(255), ForeignKey("application_question.uuid"), nullable=False)
    answer_text = Column(String(1000), nullable=True)

    application = relationship("Application", back_populates="answer")
    application_question = relationship("ApplicationQuestion", back_populates="answer")


class ApplicationAttachment(BaseAbstractModel):
    __tablename__ = "application_attachment"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    application_uuid = Column(String(255), ForeignKey("application.uuid"), nullable=False)
    name_ru = Column(String(255), nullable=True)
    name_ky = Column(String(255), nullable=True)
    attachment_type_id = Column(String(255), nullable=True)  # FK to ref_app
    model_type = Column(String(255), nullable=True)
    object_id = Column(String(255), nullable=True)  # может быть UUID или INT
    file_url = Column(String(500), nullable=True)  # внешний сервис

    application = relationship("Application", back_populates="attachment")


class ApplicationComment(BaseAbstractModel):
    __tablename__ = "application_comment"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    application_uuid = Column(String(255), ForeignKey("application.uuid"), nullable=False)
    text = Column(String(1000), nullable=False)
    model_type = Column(String(255), nullable=True)
    object_id = Column(Integer, nullable=True)
    pin = Column(String(255), nullable=True)
    user_id = Column(String(255), nullable=True)  # FK to user service
    parent_uuid = Column(String(255), nullable=True)  # self-FK

    # application = relationship("Application", back_populates="comment")
    # child = relationship("ApplicationComment", back_populates="parent")
    # parent = relationship("ApplicationComment", back_populates="child")


class ApplicationSpeaker(BaseAbstractModel):
    __tablename__ = "application_speaker"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    application_uuid = Column(String(255), ForeignKey("application.uuid"), nullable=False)
    pin = Column(String(255), nullable=True)
    user_id = Column(String(255), nullable=True)
    order_number = Column(Integer, nullable=True)
    refusal_reason_id = Column(Integer, nullable=True)  # FK to ref_app
    actual_speaker = Column(Boolean, nullable=True, default=False)

    application = relationship("Application", back_populates="speaker")


class TemplateTypeEnum(enum.Enum):
    """ Типы шаблона """
    application_template = "application_template"


class GeneratedDocument(BaseAbstractModel):
    __tablename__ = "generated_document"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    template_type = Column(Enum(TemplateTypeEnum), nullable=True)
    data = Column(JSONB, nullable=True)
    final_html = Column(Text, nullable=True)
    is_signed = Column(Boolean, nullable=True, default=False)

    application_uuid = Column(String(255), ForeignKey("application.uuid"), nullable=True)
    application = relationship("Application", back_populates="generated_documents")
    signed_document = relationship("SignedDocument", back_populates="generated_document", uselist=False)

    __table_args__ = (
        UniqueConstraint('application_uuid', 'template_type', name='uix_application_template'),
    )

    @property
    def sign(self):
        if not self.signed_document:
            return None
        return {
            "created_at": self.signed_document.created_at,
            "common_name": self.signed_document.eds_signed_data.get("cert_info_response", {}).get("commonName")
        }


class SignedDocument(BaseAbstractModel):
    __tablename__ = "signed_document"

    uuid = Column(String(255), default=lambda: str(uuid.uuid4()), primary_key=True, nullable=False, unique=True)
    signed_date = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=True)
    pin = Column(String(14), nullable=True)
    timestamp = Column(String(255), nullable=True)
    sign_from_eds = Column(Text, nullable=True)
    eds_signed_data = Column(JSONB, nullable=True)

    user_uuid = Column(String(255), ForeignKey("application_applicant.uuid"), nullable=True)
    user = relationship("ApplicationApplicant", back_populates="signed_documents")

    generated_document_uuid = Column(String(255), ForeignKey("generated_document.uuid"), nullable=False, unique=True)
    generated_document = relationship("GeneratedDocument", back_populates="signed_document")