from pydantic import BaseModel
from datetime import date


class ApplicationCertificateBaseSchema(BaseModel):
    topic: str
    issued_by: str
    start_date: date
    end_date: date
    country_id: int
    city_id: int
    additional_info: str

    class Config:
        from_attributes = True


class ApplicationCertificateResponse(ApplicationCertificateBaseSchema):
    uuid: str
    application_uuid: str


class ApplicationCertificateCreate(ApplicationCertificateBaseSchema):
    application_uuid: str


class ApplicationCertificateUpdate(ApplicationCertificateBaseSchema):
    pass
