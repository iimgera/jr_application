from pydantic import BaseModel


class ApplicationRuleBaseSchema(BaseModel):
    text_ru: str = None
    text_ky: str = None
    is_agree: bool

    class Config:
        from_attributes = True


class ApplicationRuleResponse(ApplicationRuleBaseSchema):
    uuid: str
    application_uuid: str


class ApplicationRuleCreate(ApplicationRuleBaseSchema):
    application_uuid: str


class ApplicationRuleUpdate(ApplicationRuleBaseSchema):
    pass
