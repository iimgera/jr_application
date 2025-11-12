from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional, List
from src.apps.application.schemas.application_rule import ApplicationRuleCreate


class ApplicationBaseSchema(BaseModel):
    submission_datetime: datetime = Field(..., json_schema_extra={"example": "2025-01-01T00:00:00"})
    language: str
    competition_id: int
    # status: str # todo потом посмотрим, нужно ли включать статус в базовую схему

    class Config:
        from_attributes = True


class ApplicationResponse(ApplicationBaseSchema):
    uuid: str


class ApplicationCreate(ApplicationBaseSchema):
    rules: Optional[List[ApplicationRuleCreate]] = None


class ApplicationUpdate(ApplicationBaseSchema):
    pass
