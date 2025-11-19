from datetime import datetime
from pydantic import BaseModel
from typing import Optional, List
from src.apps.application.schemas.application_rule import ApplicationRuleCreate


class ApplicationBaseSchema(BaseModel):
    language: str
    competition_id: int

    class Config:
        from_attributes = True


class ApplicationResponse(ApplicationBaseSchema):
    uuid: str
    user_id: int
    number: str
    status: str
    submission_datetime: datetime
    competition: Optional[dict] = None


class ApplicationCreate(ApplicationBaseSchema):
    rules: Optional[List[ApplicationRuleCreate]] = None


class ApplicationUpdate(ApplicationBaseSchema):
    submission_datetime: Optional[datetime] = None
