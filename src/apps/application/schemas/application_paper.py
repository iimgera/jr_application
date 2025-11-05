from pydantic import BaseModel


class ApplicationPaperResponse(BaseModel):
    uuid: str
    application_uuid: str
    text_ru: str = None
    text_ky: str = None


class ApplicationPaperCreate(BaseModel):
    application_uuid: str
    text_ru: str = None
    text_ky: str = None


class ApplicationPaperUpdate(BaseModel):
    text_ru: str = None
    text_ky: str = None
