from pydantic import BaseModel


class ApplicationQuestionBaseSchema(BaseModel):
    text_ru: str
    text_ky: str

    class Config:
        from_attributes = True


class ApplicationQuestionResponse(ApplicationQuestionBaseSchema):
    uuid: str
    application_uuid: str


class ApplicationQuestionCreate(ApplicationQuestionBaseSchema):
    application_uuid: str


class ApplicationQuestionUpdate(ApplicationQuestionBaseSchema):
    pass
