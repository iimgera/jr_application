from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional, List
from src.apps.application.schemas.application_rule import ApplicationRuleCreate


class ApplicationBaseSchema(BaseModel):
    submission_datetime: datetime
    language: str
    competition_id: int
    user_id: int
    # status: str # todo потом посмотрим, нужно ли включать статус в базовую схему

    class Config:
        from_attributes = True


class ApplicationResponse(ApplicationBaseSchema):
    uuid: str


class ApplicationCreate(ApplicationBaseSchema):
    rules: Optional[List[ApplicationRuleCreate]] = None


class ApplicationUpdate(ApplicationBaseSchema):
    pass
