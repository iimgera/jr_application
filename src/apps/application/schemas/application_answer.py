from pydantic import BaseModel


class ApplicationAnswerBaseSchema(BaseModel):
    application_question_uuid: str
    answer_text: str

    class Config:
        from_attributes = True


class ApplicationAnswerResponse(ApplicationAnswerBaseSchema):
    uuid: str
    application_uuid: str


class ApplicationAnswerCreate(ApplicationAnswerBaseSchema):
    application_uuid: str


class ApplicationAnswerUpdate(ApplicationAnswerBaseSchema):
    pass
