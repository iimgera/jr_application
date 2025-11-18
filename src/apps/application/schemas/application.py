from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional, List
from src.apps.application.schemas.application_rule import ApplicationRuleCreate


class ApplicationBaseSchema(BaseModel):
    language: str
    competition_id: int
    user_id: Optional[int] = None

    class Config:
        from_attributes = True


class ApplicationResponse(ApplicationBaseSchema):
    uuid: str


class ApplicationCreate(ApplicationBaseSchema):
    rules: Optional[List[ApplicationRuleCreate]] = None


class ApplicationUpdate(ApplicationBaseSchema):
    pass
