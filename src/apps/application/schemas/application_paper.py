from pydantic import BaseModel


class ApplicationPaperBaseSchema(BaseModel):
    text_ru: str = None
    text_ky: str = None

    class Config:
        from_attributes = True


class ApplicationPaperResponse(ApplicationPaperBaseSchema):
    uuid: str
    application_uuid: str


class ApplicationPaperCreate(ApplicationPaperBaseSchema):
    application_uuid: str


class ApplicationPaperUpdate(ApplicationPaperBaseSchema):
    pass
