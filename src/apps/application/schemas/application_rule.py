from pydantic import BaseModel


class ApplicationRuleResponse(BaseModel):
    uuid: str
    application_uuid: str
    text_ru: str = None
    text_ky: str = None
    is_agree: bool


class ApplicationRuleCreate(BaseModel):
    application_uuid: str
    text_ru: str = None
    text_ky: str = None
    is_agree: bool


class ApplicationRuleUpdate(BaseModel):
    text_ru: str = None
    text_ky: str = None
    is_agree: bool